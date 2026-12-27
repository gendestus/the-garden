"""G003-H · Which Way?"""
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
from restless import MIXED, Orchard
from rosetta import ACTIONS, probabilities
from silence import choose
from island_policy import PARAMETERS
from restless_study import EVENT, GROUPS
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 512, 151, 16
OUTCOMES = ['tick2','through4','through32']
CONTRASTS = [('target','allocation'), ('allocation','uniform'), ('target','uniform'),
             ('target','control'), ('allocation','control'), ('heading','control'),
             ('sample_target','sample_control')]


def combine(allocation, heading):
    """Keep stay, harvest and total movement mass. Swap conditional heading."""
    result = allocation.copy()
    result[1:5] = allocation[1:5].sum() * (heading[1:5]/heading[1:5].sum())
    return result


def arms(p, q):
    return dict(target=p, control=q, allocation=combine(p,q),
                heading=combine(q,p), uniform=combine(p,np.ones(6)))


def rollout(world, word, forced=None):
    state = deepcopy(world)
    w, s, r = state.w, state.sender, state.receiver
    w.inbox[0,r] = word
    shared = []
    for tick in range(1,33):
        old = w.energy[0].copy()
        site = w.zone[0,w.flat(w.pos[0])]
        action, marks, state.memory = choose(w,state.memory,*state.controllers)
        if tick == 1:
            if forced is not None:
                action[0,r] = forced
            first = int(action[0,r])
        w.step(action,marks,'free')
        won = (old>0) & (w.energy[0]>old-1)
        if won[s] and won[r] and site[s]==site[r]:
            shared.append([tick,int(site[s])])
    return first, shared


def encounter(seed, index, split, policies):
    world = Orchard(seed,index,split,policies)
    event = world.find()
    row = dict(index=index,event=event)
    if event is None:
        return row
    w, r = world.w, world.receiver
    def distribution(word):
        inbox = w.inbox.copy()
        inbox[0,r] = word
        return probabilities(policies[world.languages[r]],w.observe(),w.energy,
                             inbox,world.memory)[0,r,:6].tolist()

    control = world.raw if seed==MIXED else 0
    paths = [rollout(world,world.target,a)[1] for a in range(6)]
    first, actual = rollout(world,world.target)
    if paths[first]!=actual:
        raise ValueError('Forced replay disagrees with sampled action')
    row.update(p=distribution(world.target),q=distribution(control),paths=paths,
               first=first,baseline=rollout(world,control))
    return row


def counts(path):
    return [sum(i==2 for i,_ in path),sum(i<=4 for i,_ in path),len(path)]


def scores(row):
    outcomes = np.array([counts(path) for path in row['paths']])
    weights = arms(np.array(row['p']),np.array(row['q']))
    result = {key:value@outcomes for key,value in weights.items()}
    result['sample_target'] = outcomes[row['first']]
    result['sample_control'] = np.array(counts(row['baseline'][1]))
    return result


def worker(job):
    seed,start,policies,cache = job
    path = cache/f'{seed}-{start}.json.gz'
    if not path.exists():
        print('G003-H',seed,start,flush=True)
        temp = path.with_suffix('.tmp')
        with gzip.open(temp,'wt',encoding='utf8',compresslevel=2) as f:
            for i in range(start,min(start+BLOCK,COUNT)):
                record = encounter(seed,i,SPLIT,policies)
                f.write(json.dumps(record,separators=(',',':'))+'\n')
        temp.replace(path)
    return path


def publish(out, groups):
    out.mkdir(parents=True,exist_ok=True)
    events, paths, estimates, table = [], [], [], []
    for seed,rows in groups.items():
        if [row["index"] for row in rows] != list(range(COUNT)):
            raise ValueError("Missing or duplicate island records")
        data = []
        for row in rows:
            key = [seed,row['index']]
            if row['event'] is None:
                events.append(key+['']*(len(EVENT)+2))
                continue
            data.append(scores(row))
            action, baseline = row['baseline']
            events.append(key+row['event']+[ACTIONS[row['first']],ACTIONS[action]])
            for i,path in enumerate(row['paths']):
                paths.append(key+[ACTIONS[i],row['p'][i],row['q'][i],json.dumps(path)])
            paths.append(key+['sample_control','','',json.dumps(baseline)])
        n = len(data)
        if n < 2:
            raise ValueError('Too few eligible islands')
        means = {}
        for a,b in CONTRASTS:
            x,y = (np.stack([d[k] for d in data]) for k in (a,b))
            diff = x-y
            half = t.ppf(.975,n-1)*diff.std(axis=0,ddof=1)/np.sqrt(n)
            for j,metric in enumerate(OUTCOMES):
                m,h = diff[:,j].mean(),half[j]
                estimates.append([seed,n,a,b,metric,x[:,j].mean(),y[:,j].mean(),m,m-h,m+h])
                means[a,b,metric] = f'{m:+.4f} [{m-h:+.4f}, {m+h:+.4f}]'
        for a,b in [('target','allocation'),('allocation','control'),('allocation','uniform')]:
            table.append(f'| {seed} | {n} | {a} − {b} | '+ ' | '.join(
                means[a,b,k] for k in OUTCOMES)+' |')

    def write(name,header,rows):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(['population',*header])
            writer.writerows(rows)

    write('events.csv',['island',*EVENT,'target_action','control_action'],events)
    write('paths.csv',['island','action','p','q','shared_tick_site'],paths)
    write('estimates.csv','n arm comparison metric mean_a mean_b delta lower upper'.split(),estimates)
    (out/'WhichWay.md').write_bytes(Path('WhichWay.md').read_bytes())
    (out/'field-note-22.md').write_text(f"""# The Garden · Field Note 22

## Which Way?

[Last time](../G003-G/field-note-21.md), two partners often ate together
just two ticks after a signal. A random step spoiled much of the advantage.
But a silent listener can already see its surroundings. Would it pick a useful
direction on its own if it were just as likely to move?

We tried every first action in the same encounter. We then weighted those six
futures by how likely each action was. The listener always heard the target
during these replays. We borrowed different parts of its decision from silence
(or the untranslated mark in mixed population 3503).

* **Target − allocation** measures the contribution of changing direction
  preferences while holding the overall chance of moving fixed.
* **Allocation − control** measures the effect of reallocating probability
  among moving, staying and harvesting with baseline direction preferences.
* **Allocation − uniform** asks how useful those baseline preferences were
  compared with choosing a direction at random.

Each entry gives extra shared harvests per eligible island and a paired 95%
interval. Read the first row at tick two as the primary test. A positive
interval there supports a useful change in heading preferences. An interval
spanning zero leaves that contribution unresolved.

| Population | Eligible | Comparison | Tick 2 only | Through 4 | Through 32 |
|---|---:|---|---:|---:|---:|
{chr(10).join(table)}

These are two selected populations and their mixture. Even useful heading
changes could come from a fixed bias in the listener. This test cannot tell
us whether the sender encoded a location.

See the [protocol](WhichWay.md), [all estimates](estimates.csv),
[encounters](events.csv) and [action replays](paths.csv).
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
    weights = {s:np.asarray(policies[f'{s}-joint']['2048']) for s in GROUPS if s!=MIXED}
    if any(x.shape!=(PARAMETERS,) or not np.isfinite(x).all() for x in weights.values()):
        raise ValueError('Invalid policy')
    files = 'island island_policy signaling commons silence silence_study first_word restless restless_study rosetta which_way_study'
    names = [p+'.py' for p in files.split()]+['WhichWay.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,block=BLOCK,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-H')/hashlib.sha256(meta.encode()).hexdigest()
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
