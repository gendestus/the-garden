"""G003-N · In the Wild"""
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

from copy import deepcopy
from reply_study import record
from second_knock_study import estimate
from four_ticks import Trace
from restless import HORIZONS, TICKS
from island_policy import PARAMETERS
from restless_study import EVENT
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 3072, 211, 16
GROUPS = (3405,)
COHORTS = (3,7,6)
WORDS = (3,7,6,0)
PAIRS = ((3,7),(3,0),(3,6),(6,7),(6,0),(7,0))
METRICS = ('tick2','by4','by8','by32','move','east','west','eat')


def select(world,word):
    w = world.w
    while w.tick<TICKS-max(HORIZONS) and w.energy.any():
        source = world.advance(True)
        if w.tick<world.start:
            continue
        eligible = np.flatnonzero((w.inbox[0]==word) & (w.energy[0,source]>0))
        if len(eligible):
            world.receiver = r = int(world.select.choice(eligible))
            world.sender = s = int(source[r])
            return [world.start,w.tick,s,r,int(world.languages[s]),int(world.languages[r]),
                    word,word,int(world.last_fail[r]>=0),int(w.energy[0,s]),
                    int(w.energy[0,r]),int((w.energy>0).sum())]
    return None


def replay(world,word):
    state = deepcopy(world)
    state.w.inbox[0,state.receiver] = word
    meals = []
    for tick in range(1,33):
        state.advance()
        if tick==1:
            action = state.last_frame['act'][state.receiver]
        record(state,tick,meals)
    return dict(action=action,meals=meals)


def encounter(seed,index,split,policies):
    world = Trace(seed,index,split,policies)
    cohort = COHORTS[index%3]
    event = select(world,cohort)
    row = dict(index=index,event=event,cohort=cohort)
    if event is not None:
        row['paths'] = {str(k):replay(world,k) for k in WORDS}
    return row


def scores(path):
    ticks = [i for i,_ in path['meals']]
    a = path['action']
    return [int(2 in ticks),sum(i<=4 for i in ticks),sum(i<=8 for i in ticks),
            len(ticks),int(1<=a<=4),int(a==4),int(a==3),int(a==5)]


def worker(job):
    seed,start,policies,cache = job
    path = cache/f'{seed}-{start}.json.gz'
    if not path.exists():
        print('G003-N',seed,start,flush=True)
        temp = path.with_suffix('.tmp')
        with gzip.open(temp,'wt',encoding='utf8',compresslevel=2) as f:
            for i in range(start,min(start+BLOCK,COUNT)):
                record = encounter(seed,i,SPLIT,policies)
                f.write(json.dumps(record,separators=(',',':'))+'\n')
        temp.replace(path)
    return path
def publish(out,groups):
    out.mkdir(parents=True,exist_ok=True)
    rows = groups[3405]
    if [r['index'] for r in rows]!=list(range(COUNT)):
        raise ValueError('Incomplete island sequence')
    data = [r for r in rows if r['event'] is not None]
    if len(data)<2:
        raise ValueError('Too few encounters')

    def write(name,header,values):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(values)

    write('events.csv',['island','cohort',*EVENT],
          ([r['index'],r['cohort'],*(r['event'] or ['']*len(EVENT))] for r in rows))
    write('paths.csv',['island','cohort','heard','action',*METRICS,'shared_tick_site'],
          ([r['index'],r['cohort'],k,p['action'],*scores(p),json.dumps(p['meals'])]
           for r in data for k,p in r['paths'].items()))
    estimates,table = [],[]
    for c in COHORTS:
        subset = [r for r in data if r['cohort']==c]
        if len(subset)<2:
            raise ValueError('Too few encounters in cohort '+str(c))
        values = {k:np.array([scores(r['paths'][str(k)]) for r in subset]) for k in WORDS}
        for a,b in PAIRS:
            for j,k in enumerate(METRICS):
                result = estimate(list(zip(values[a][:,j],values[b][:,j])))
                estimates.append([c,a,b,k,*result])
                n,x,y,m,lo,hi = result
                if (a,b)==(3,7) and k in ('tick2','by8','by32','move'):
                    table.append(f'| {c} | {n} | {k} | {x:.4f} | {y:.4f} | {m:+.4f} [{lo:+.4f}, {hi:+.4f}] |')
    write('estimates.csv','cohort a b metric n mean_a mean_b delta lower upper'.split(),estimates)
    (out/'Wild.md').write_bytes(Path('Wild.md').read_bytes())
    (out/'field-note-28.md').write_text(f"""# The Garden · Field Note 28

## In the Wild

[Last time](../G003-M/field-note-27.md) we changed a 7 to a 3 after
an engineered exchange. The pair often ate together one step later.
Would the same contrast appear in an ordinary conversation?

We let each island run freely until a listener received its assigned
mark. We then replayed that moment, changing one inbox for one decision.
The first column identifies what actually arrived. Each comparison holds
the island and its history fixed.

| Original mark | Eligible | Outcome | Heard 3 | Heard 7 | Difference and paired 95% interval |
|---|---:|---|---:|---:|---:|
{chr(10).join(table)}

Read the first row first. A wholly positive interval supports an immediate
benefit from preserving a naturally delivered 3 instead of replacing it
with 7. A wholly negative interval favors 7. An interval including zero
leaves the direction unresolved.

Tick2 counts the second decision after delivery. By8 and by32 count shared
harvests through those decisions. Move measures the first movement request.
The original marks occur in different situations. Comparisons between
cohorts cannot tell us what caused the sender to choose a mark.

[Protocol](Wild.md) · [All comparisons including silence and 6](estimates.csv) ·
[Encounters](events.csv) · [Replays](paths.csv)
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study first_word restless restless_study four_ticks second_knock_study rosetta return_signal_study reply_study wild_study'
    names = [p+'.py' for p in files.split()]+['Wild.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,block=BLOCK,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-N')/hashlib.sha256(meta.encode()).hexdigest()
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
