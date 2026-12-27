"""G003-I · The Second Knock"""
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

from copy import deepcopy
from four_ticks import Trace
from island_policy import PARAMETERS
from restless_study import EVENT
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 512, 161, 16
GROUPS = (3405,3403)
# First delivery, then which later matching marks to erase after routing.
ARMS = {'natural':(True,'none'), 'silent':(False,'none'),
        'once':(True,'sender'), 'blocked':(False,'sender'),
        'others':(False,'others'), 'all':(False,'all')}
PAIRS = [('silent','blocked'),('natural','once'),('natural','silent'),
         ('once','blocked'),('silent','others'),('silent','all')]


def erase(rule, source, sender):
    return rule == 'all' or (rule == 'sender' and source == sender) or (
        rule == 'others' and source != sender)


def replay(world, arm):
    state = deepcopy(world)
    first, rule = ARMS[arm]
    r,s = state.receiver,state.sender
    if not first:
        state.w.inbox[0,r] = 0
    meals, contacts = [], []
    for tick in range(1,33):
        source = int(state.advance()[r])
        won = state.last_frame['won']
        if won[s]>=0 and won[s]==won[r]:
            meals.append([tick,won[s]])
        # Incoming after this step affects the next decision.
        if tick<32 and state.w.inbox[0,r]==state.target:
            cut = erase(rule,source,s)
            contacts.append([tick+1,source,cut])
            if cut:
                state.w.inbox[0,r] = 0
    return dict(meals=meals,contacts=contacts)


def encounter(seed,index,split,policies):
    world = Trace(seed,index,split,policies)
    event = world.find()
    row = dict(index=index,event=event)
    if event is not None:
        row['paths'] = {arm:replay(world,arm) for arm in ARMS}
    return row


def lead_site(paths):
    if any(t==2 for t,_ in paths['silent']['meals']):
        return None
    return next((site for t,site in paths['natural']['meals'] if t==2),None)


def outcomes(path, site):
    meals = path['meals']
    result = {f'by{k}':sum(t<=k for t,_ in meals) for k in (4,8,16,32)}
    if site is not None:
        result['catchup'] = int(any(t>2 and s==site for t,s in meals))
    return result


def worker(job):
    seed,start,policies,cache = job
    path = cache/f'{seed}-{start}.json.gz'
    if not path.exists():
        print('G003-I',seed,start,flush=True)
        temp = path.with_suffix('.tmp')
        with gzip.open(temp,'wt',encoding='utf8',compresslevel=2) as f:
            for i in range(start,min(start+BLOCK,COUNT)):
                record = encounter(seed,i,SPLIT,policies)
                f.write(json.dumps(record,separators=(',',':'))+'\n')
        temp.replace(path)
    return path


def estimate(values):
    x,y = np.asarray(values,float).T
    d = x-y
    half = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d)) if len(d)>1 else None
    bounds = (d.mean()-half,d.mean()+half) if half is not None else ('','')
    return [len(d),x.mean(),y.mean(),d.mean(),*bounds]


def publish(out,groups):
    out.mkdir(parents=True,exist_ok=True)
    events,paths,estimates,table = [],[],[],[]
    for seed,rows in groups.items():
        if [row['index'] for row in rows]!=list(range(COUNT)):
            raise ValueError('Incomplete island sequence')
        data = []
        for row in rows:
            key = [seed,row['index']]
            if row['event'] is None:
                events.append(key+['']*(len(EVENT)+1))
                continue
            site = lead_site(row['paths'])
            events.append(key+row['event']+['' if site is None else site])
            data.append({a:outcomes(p,site) for a,p in row['paths'].items()})
            for a,p in row['paths'].items():
                paths.append(key+[a,json.dumps(p['meals']),json.dumps(p['contacts'])])
        if len(data)<2:
            raise ValueError('Too few eligible islands')
        for a,b in PAIRS:
            for metric in ('by32','by4','by8','by16','catchup'):
                if metric=='catchup' and a!='silent':
                    continue
                values = [(d[a][metric],d[b][metric]) for d in data if metric in d[a]]
                if not values:
                    continue
                result = estimate(values)
                estimates.append([seed,a,b,metric,*result])
                if a=='silent' and b=='blocked':
                    n,x,y,m,lo,hi = result
                    ci = f'[{lo:+.3f}, {hi:+.3f}]' if n>1 else 'unavailable'
                    table.append(f'| {seed} | {metric} | {n} | {x:.3f} | {y:.3f} | {m:+.3f} {ci} |')

    def write(name,header,rows):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(['population',*header])
            writer.writerows(rows)

    write('events.csv',['island',*EVENT,'lead_site'],events)
    write('paths.csv',['island','arm','shared_tick_site','matching_tick_source_erased'],paths)
    write('estimates.csv','arm comparison metric n mean_a mean_b delta lower upper'.split(),estimates)
    (out/'SecondKnock.md').write_bytes(Path('SecondKnock.md').read_bytes())
    (out/'field-note-23.md').write_text(f"""# The Garden · Field Note 23

## The Second Knock

In [Which Way?](../G003-H/field-note-22.md), we erased one signal. In 51
of 58 early leads in population 3405, the pair still ate together at the
same site later in the silent replay. We had left the sender free to try again.

This time both columns start with the first delivery erased. In the first,
all later messages get through. In the second, we remove every later copy
of that mark from that sender to that listener through decision 32.

| Population | Outcome | Islands | Repeats allowed | Repeats blocked | Difference and 95% interval |
|---|---|---:|---:|---:|---:|
{chr(10).join(table)}

The by32 row for 3405 is the primary test. It counts shared harvests per
eligible island through tick 32. A wholly positive interval supports a
benefit from later deliveries after the first was missed. An interval
including zero leaves that benefit unresolved. Earlier windows show timing.

Catchup is a fraction among cases where only the natural pair shared at
tick two. Did the pair share that same site during ticks 3–32? This subset
depends on replay outcomes and is descriptive. Rows are omitted if empty.
A repeat can help without the sender knowing whether anyone heard it.

[Protocol](SecondKnock.md) · [All comparisons](estimates.csv) ·
[Encounters](events.csv) · [Delivery and meal records](paths.csv)
""",encoding='utf8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    raw = Path('artifacts/G003-B/policies.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE:
        raise ValueError('Expected published G003-B policies')
    policies = json.loads(raw)
    weights = {s:np.asarray(policies[f'{s}-joint']['2048']) for s in GROUPS}
    if any(x.shape!=(PARAMETERS,) or not np.isfinite(x).all() for x in weights.values()):
        raise ValueError('Invalid policy')
    files = 'island island_policy signaling commons silence silence_study first_word restless restless_study four_ticks second_knock_study'
    names = [p+'.py' for p in files.split()]+['SecondKnock.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,block=BLOCK,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-I')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    groups = {}
    with ProcessPoolExecutor(args.workers) as pool:
        for seed in GROUPS:
            jobs = [(seed,i,weights,cache) for i in range(0,COUNT,BLOCK)]
            groups[seed] = []
            for path in pool.map(worker,jobs):
                with gzip.open(path,'rt',encoding='utf8') as f:
                    groups[seed].extend(map(json.loads,f))
    publish(args.output,groups)
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
