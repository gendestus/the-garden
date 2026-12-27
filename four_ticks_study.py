"""G003-G · The Four-Tick Mystery. Fixed policies, matched island branches."""
import argparse
import csv
import gzip
import hashlib
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import t

from four_ticks import AFTER, ARMS, METRICS, MIXED, encounter, metrics, replaced, window
from island_policy import PARAMETERS
from restless_study import EVENT, GROUPS
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 512, 141, 16
WINDOWS = (4,32)
OUT = ['shared','disjoint','pair_meals','meals']
DISPLAY = ('target','silent','restore','block','random')


def worker(job):
    seed,start,policies,cache = job
    path = cache/f'{seed}-{start}.json.gz'
    if not path.exists():
        print('G003-G',seed,start,flush=True)
        temp = path.with_suffix('.tmp')
        with gzip.open(temp,'wt',encoding='utf8',compresslevel=2) as f:
            for i in range(start,min(start+BLOCK,COUNT)):
                record = encounter(seed,i,SPLIT,policies)
                f.write(json.dumps(record,separators=(',',':'))+'\n')
        temp.replace(path)
    return path


def arms(seed):
    return DISPLAY+(('raw',) if seed==MIXED else ())


def aggregate(record):
    s,r = record['event'][2:4]
    prefix,paths = record['prefix'],record['paths']
    before = [metrics(f,s,r,prefix[0]) for f in prefix]
    per_tick = {'before':np.asarray(before,float)}
    totals = {}
    for arm,path in paths.items():
        per_tick[arm] = np.array([metrics(f,s,r,path[0]) for f in path],float)
        totals[arm] = np.array([window(path,s,r,h) for h in WINDOWS])
    for table in (per_tick,totals):
        table['random'] = np.mean([table[a] for a in ARMS[4:]],axis=0)
    return per_tick,totals


def estimate(values):
    values = np.asarray(values,float)
    values = values[np.isfinite(values)]
    n = len(values)
    if not n:
        return [0,None,None,None]
    mu = values.mean()
    if n<2 or np.ptp(values)==0:
        return [n,mu,None,None]
    half = t.ppf(.975,n-1)*values.std(ddof=1)/np.sqrt(n)
    return [n,mu,mu-half,mu+half]


def collect(seed,paths):
    events,details,cases = [],[],{}
    traces = {name:[] for name in ('before',*arms(seed))}
    totals = {name:[] for name in arms(seed)}
    for path in paths:
        with gzip.open(path,'rt',encoding='utf8') as f:
            for line in f:
                i = len(events)
                record = json.loads(line)
                if 'event' not in record:
                    events.append([seed,i,record['start'],*([None]*(len(EVENT)-1)),None])
                    continue
                event = record['event']
                s,r = event[2:4]
                branches = record['paths']
                action = branches['target'][0]['act'][r]
                events.append([seed,i,*event,action])
                ticks,summary = aggregate(record)
                for name in traces:
                    traces[name].append(ticks[name])
                for name in totals:
                    totals[name].append(summary[name])
                for j,h in enumerate(WINDOWS):
                    def flip(a,b):
                        return replaced(branches[a],branches[b],s,r,h)
                    for name in branches:
                        details.append([seed,i,h,name,*summary[name][j],
                                        flip(name,'silent'),flip('silent',name)])
                delta = summary['target'][0,0]-summary['silent'][0,0]
                for label in ('first', 'gain' if delta>0 else 'loss' if delta<0 else 'tie'):
                    if label not in cases and all(c['island']!=i for c in cases.values()):
                        cases[label] = dict(population=seed,island=i,label=label,**record)
    if len(events)!=COUNT or not totals['target']:
        raise ValueError(f'Check island coverage for {seed}')
    timeline,estimates = [],[]
    for name,rows in traces.items():
        matrix = np.stack(rows)
        for j in range(matrix.shape[1]):
            tick = j-8 if name=='before' else j+1
            for k,metric in enumerate(METRICS):
                vals = matrix[:,j,k]
                finite = vals[np.isfinite(vals)]
                timeline.append([seed,name,tick,metric,len(finite),
                                 finite.mean() if len(finite) else None])
    comparisons = [('target','silent'),('restore','silent'),('target','restore'),
                   ('target','block'),('target','random')]
    if seed==MIXED:
        comparisons.append(('target','raw'))
    for a,b in comparisons:
        for j,h in enumerate(WINDOWS):
            diff = np.stack(totals[a])[:,j]-np.stack(totals[b])[:,j]
            for k,m in enumerate(OUT):
                estimates.append([seed,a,b,h,m,*estimate(diff[:,k])])
            estimates.append([seed,a,b,h,'other_meals',*estimate(diff[:,3]-diff[:,2])])
    return events,details,timeline,estimates,list(cases.values())


def publish(out,rows,cases):
    out.mkdir(parents=True)
    for name,header,data in [
        ('events',['population','island',*EVENT,'target_action'],rows[0]),
        ('windows',['population','island','horizon','arm',*OUT,'replaced_vs_silent','reverse_replaced'],rows[1]),
        ('timeline',['population','arm','tick','metric','n','mean'],rows[2]),
        ('estimates',['population','a','b','horizon','metric','n','mean','low','high'],rows[3])]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(data)
    template = Path('casebook.html').read_text(encoding='utf8')
    (out/'casebook.html').write_text(template.replace('__CASES__',json.dumps(cases,separators=(',',':'))),
                                     encoding='utf8')
    lookup = {(s,a,b,h,m):(n,v,lo,hi) for s,a,b,h,m,n,v,lo,hi in rows[3]}
    table,mechanism = [],[]
    for s in GROUPS:
        def fmt(a,b,h,m):
            n,v,lo,hi = lookup[s,a,b,h,m]
            return f'{v:+.3f} [{lo:+.3f}, {hi:+.3f}]' if lo is not None else f'{v:+.3f} [NA]'
        group = 'Mixed' if s==MIXED else str(s)
        for control in (('silent','raw') if s==MIXED else ('silent',)):
            n = lookup[s,'target',control,4,'shared'][0]
            values = [fmt('target',control,h,m) for h,m in
                      [(4,'shared'),(4,'pair_meals'),(4,'meals'),(32,'shared')]]
            table.append(f'| {group} | {control} | {n} | '+' | '.join(values)+' |')
        gaps = [fmt(a,b,4,'shared') for a,b in
                [('restore','silent'),('target','restore'),('target','block'),('target','random')]]
        mechanism.append(f'| {group} | '+' | '.join(gaps)+' |')
    note = f"""# The Garden · Field Note 21

## The Four-Tick Mystery

In [The Restless Orchard](../G003-F/field-note-20.md), most of the extra
meals at tick four went to the sender and listener. Did they eat together?

We replayed one encounter per eligible island. A shared harvest counts
only when both partners earned a meal at the same site on the same tick.
One such event contributes two pair meals. A third winner also counts
toward the island total.

### What changed by the fourth tick?

Entries are target minus control per encounter, with exploratory 95%
paired island intervals. On mixed islands the target is a single translated
delivery. Raw leaves it untranslated. Silent removes just that delivery.

| Population | Control | Islands | Shared by 4 | Pair meals by 4 | All meals by 4 | Shared by 32 |
|---|---|---:|---:|---:|---:|---:|
{chr(10).join(table)}

### Does the first movement explain it?

We changed only the first movement request after delivery. Restore gives
the silent listener the target's movement request. Block turns that request
into a stay. Random averages all four directions. Nonmovement target
decisions do not trigger an override. These are differences in shared
harvests through tick four across all selected encounters.

| Population | Restore − silent | Target − restore | Target − block | Target − random |
|---|---:|---:|---:|---:|
{chr(10).join(mechanism)}

If restoration recovers the gain and blocking removes it, the initial
movement is a candidate explanation. Memory, signaling and subsequent
choices can still differ. A small difference is not proof of equivalence.

Download [the casebook](casebook.html) and open it locally to compare
the same moment in two worlds. Cases include deliberately selected examples
and cannot estimate frequencies. See the [protocol](FourTicks.md),
[tick records](timeline.csv) and [paired estimates](estimates.csv).
"""
    (out/'field-note-21.md').write_text(note,encoding='utf8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    raw = Path('artifacts/G003-B/policies.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE:
        raise ValueError('Expected published G003-B policies')
    policies = json.loads(raw)
    weights = {s:np.asarray(policies[f'{s}-joint']['2048']) for s in GROUPS if s!=MIXED}
    if any(x.shape!=(PARAMETERS,) or not np.isfinite(x).all() for x in weights.values()):
        raise ValueError('Invalid policy')
    files = 'island island_policy signaling commons silence silence_study first_word restless restless_study four_ticks four_ticks_study'
    names = [p+'.py' for p in files.split()]+['casebook.html']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,block=BLOCK,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-G')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    rows = [[],[],[],[],[]]
    with ProcessPoolExecutor(args.workers) as pool:
        for seed in GROUPS:
            jobs = [(seed,i,weights,cache) for i in range(0,COUNT,BLOCK)]
            for dest,source in zip(rows,collect(seed,pool.map(worker,jobs))):
                dest.extend(source)
    publish(args.output,rows,rows[-1])
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
