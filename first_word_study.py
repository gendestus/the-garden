"""G003-E · The First Word. No training or dictionary fitting."""
import argparse
import csv
import hashlib
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import t

from apprenticeship_study import STEPS
from first_word import METRICS, TARGET, contact, dictionaries, spatial
from island_policy import PARAMETERS
from rosetta import POPS, contexts
from silence_study import SOURCE

COUNT, SPLIT, TICKS, PAIRS = 64, 121, 512, 16
ARMS = {'all':('natural',), 'first':('natural','silent','common'),
        'beacon':('target','silent','common')}


def worker(job):
    key,weights,cache = job
    u,kind,arm,seed = key
    path = cache/('-'.join(map(str,key))+'.json')
    if path.exists():
        return json.loads(path.read_text())
    print('G003-E',*key,flush=True)
    if kind=='contact':
        data = contact(weights,seed,dictionaries(PAIRS)[arm],COUNT,SPLIT,TICKS).tolist()
    else:
        rows,totals = spatial(seed,weights,COUNT,SPLIT+(2 if kind=='beacon' else 1),
                              TICKS,kind,arm)
        data = [rows,totals.tolist()]
    temp = path.with_suffix('.tmp')
    temp.write_text(json.dumps(data,allow_nan=False))
    temp.replace(path)
    return data


def interval(x):
    a = np.asarray(x,float)
    if not len(a):
        return [0,None,None,None]
    mu = a.mean()
    if len(a)<2 or not np.ptp(a):
        return [len(a),mu,None,None]
    width = t.ppf(.975,len(a)-1)*a.std(ddof=1)/np.sqrt(len(a))
    return [len(a),mu,mu-width,mu+width]


def comparisons(results):
    estimates = []
    for u in STEPS:
        names = dictionaries(PAIRS) if u==STEPS[-1] else ('raw','single')
        arms = {name:np.mean([results[u,'contact',name,side] for side in (0,1)],0)
                for name in names}
        gaps = {'single-raw':arms['single']-arms['raw']}
        if u==STEPS[-1]:
            gaps['full-raw'] = arms['full']-arms['raw']
            gaps['full-single'] = arms['full']-arms['single']
            gaps['full-broken'] = arms['full']-np.mean([arms[f'broken{j}']
                for j in range(1,9) if j!=6],0)
            gaps['with-without'] = np.mean([arms[f'with{i}']-arms[f'without{i}']
                                           for i in range(PAIRS)],0)
        for label,diff in gaps.items():
            for j,m in enumerate(('survival','joint63')):
                estimates.append([u,'contact','both',label,m,*interval(diff[:,j])])
        for seed in POPS:
            for kind in ('first','beacon'):
                base = ARMS[kind][0]
                records = results[u,kind,base,seed][0]
                for control in ARMS[kind][1:]:
                    other = results[u,kind,control,seed][0]
                    if [r[:5] for r in records]!=[r[:5] for r in other]:
                        raise ValueError('Unmatched intervention')
                    for j,m in enumerate(METRICS,5):
                        if kind=='beacon' and m in ('toward_sender','away_sender','shared','sender_ticks','sender_remaining'):
                            continue
                        delta = [a[j]-b[j] for a,b in zip(records,other)]
                        estimates.append([u,kind,seed,base+'-'+control,m,*interval(delta)])
    return estimates


def report(out,estimates):
    lookup = {tuple(r[:5]):r[5:] for r in estimates}
    end = STEPS[-1]

    def fmt(u,kind,s,contrast,m):
        n,mu,low,high = lookup[u,kind,s,contrast,m]
        if not n:
            return 'NA'
        bounds = 'NA' if low is None else f'{low:+.3f}, {high:+.3f}'
        return f'{mu:+.3f} [{bounds}]'

    def effect(label,u=end):
        return fmt(u,'contact','both',label,'survival')

    history = []
    for u in STEPS:
        line = [str(u),effect('single-raw',u)]
        for s in POPS:
            line.append(fmt(u,'first',s,'natural-silent','shared'))
        history.append('| '+' | '.join(line)+' |')
    probes = []
    for seed in POPS:
        for kind in ('first','beacon'):
            label = ARMS[kind][0]+'-silent'
            n = lookup[end,kind,seed,label,'toward_site'][0]
            line = [f'{seed} · {kind}',str(n)]
            for m in ('toward_site','entered','harvested'):
                line.append(fmt(end,kind,seed,label,m))
            probes.append('| '+' | '.join(line)+' |')
    note = f"""# The Garden · Field Note 19

## The First Word

In [The Rosetta Stone](../G003-D/field-note-18.md), all three of the
best arbitrary dictionaries paired 3405's mark 6 with 3403's mark 8.
We took that clue to fresh islands. What happens if we change just
those two deliveries and leave every other mark alone?

### Survival in mixed populations

| Comparison | Change in ticks per inhabitant [95% interval] |
|---|---:|
| Single correspondence minus raw | {effect('single-raw')} |
| Full dictionary minus raw | {effect('full-raw')} |
| Full minus single | {effect('full-single')} |
| Full minus average broken dictionary | {effect('full-broken')} |
| Random dictionaries with the link minus matched controls | {effect('with-without')} |

The single rule merges some incoming symbols. The other dictionaries
are reversible and breaking one link also changes a second link.

### Did listeners help?

First trials change one natural delivery near a ripe joint resource.
Beacon trials send one mark from an invisible point at a resource.
Entries are probability differences versus silence. Toward measures one
step. Entry and participation at that site have a 32-decision horizon.

| Population and test | Islands | Toward | Entered | Harvested |
|---|---:|---:|---:|---:|
{chr(10).join(probes)}

### When did the association appear?

The final two columns measure the change in probability that the original
sender and receiver both earned a meal in the same harvest at that site,
compared with suppressing just the focal delivery.

| Update | Translation gain in ticks | 3405 shared | 3403 shared |
|---:|---:|---:|---:|
{chr(10).join(history)}

These intervals describe islands for two selected populations. Repeated
checkpoints share maps. A response to a mark can change movement without
conveying a location or a common meaning. See [the protocol](../../FirstWord.md)
and [all contrasts](estimates.csv) for common-mark controls and sender survival.
"""
    (out/'field-note-19.md').write_text(note,encoding='utf8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    raw = Path('artifacts/G003-B/policies.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE:
        raise ValueError('Expected published G003-B policy bytes')
    policies = json.loads(raw)
    maps = dictionaries(PAIRS)
    files = 'island island_policy signaling commons silence silence_study rosetta first_word first_word_study'
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,ticks=TICKS,pairs=PAIRS,
                           steps=STEPS,python=platform.python_version(),numpy=np.__version__,
                           scipy=scipy.__version__,code={p:hashlib.sha256(Path(p+'.py').read_bytes()).hexdigest()
                                                       for p in files.split()}),indent=2,sort_keys=True)
    cache = Path('runs/G003-E')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs,history = [],[]
    for u in STEPS:
        weights = [np.asarray(policies[f'{s}-joint'][str(u)]) for s in POPS]
        for seed,x in zip(POPS,weights):
            if x.shape!=(PARAMETERS,) or not np.isfinite(x).all():
                raise ValueError(seed,u)
            grid,p = contexts(x)
            word = TARGET[seed]
            history.append([u,seed,word,*[p[grid[:,1]==f,6+word].mean() for f in (0,1)],
                            *[p[grid[:,4]==h,5].mean() for h in (0,word)]])
            for kind,arms in ARMS.items():
                jobs.extend(((u,kind,a,seed),x,cache) for a in arms)
        for a in (maps if u==STEPS[-1] else ('raw','single')):
            jobs.extend(((u,'contact',a,side),weights,cache) for side in (0,1))
    results = {}
    with ProcessPoolExecutor(args.workers) as pool:
        for (key,_,_),result in zip(jobs,pool.map(worker,jobs)):
            results[key] = result
    estimates = comparisons(results)
    contacts,events,probes = [],[],[]
    for (u,kind,a,s),data in results.items():
        if kind=='contact':
            contacts.extend([u,a,POPS[s],j,*row] for j,row in enumerate(data))
        elif kind=='all':
            events.extend([u,s,j,*counts,*sums] for j,(counts,sums) in enumerate(zip(data[1],data[0])))
        else:
            probes.extend([u,s,kind,a,*row] for row in data[0])
    out = args.output
    out.mkdir(parents=True)
    (out/'manifest.json').write_text(meta)
    (out/'maps.json').write_text(json.dumps({k:v.tolist() for k,v in maps.items()},indent=2))
    for name,header,rows in [
        ('contact',['update','map','first_population','island','survival','joint63','changed'],contacts),
        ('events',['update','seed','island','target','joint_site','eligible','delivered',*METRICS],events),
        ('probes',['update','seed','kind','arm','island','decision','receiver','sender','site',*METRICS],probes),
        ('history',['update','seed','mark','send_absent','send_present','eat_silence','eat_mark'],history),
        ('estimates',['update','kind','seed','contrast','metric','n','mean','low','high'],estimates)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)
    report(out,estimates)


if __name__=='__main__':
    main()
