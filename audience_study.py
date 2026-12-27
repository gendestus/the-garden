"""G003-M · Who Heard It?"""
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
from island_policy import PARAMETERS
from restless_study import EVENT
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 1536, 201, 16
GROUPS = (3405,)
ARMS = {'unchanged':(7,7),'listener':(3,7),'others':(7,3),'everyone':(3,3),'mute':(0,7)}
PAIRS = [('listener','unchanged'),('others','unchanged'),('everyone','unchanged'),
         ('everyone','others'),('listener','mute'),('mute','unchanged')]
METRICS = ('tick4','by4','by8','by32','move3','eat3')


def edit(inbox,sources,s,r,arm):
    direct,other = ARMS[arm]
    result = inbox.copy()
    for i,src in enumerate(sources):
        if src==s and inbox[i]==7:
            result[i] = direct if i==r else other
    return result


def encounter(seed,index,split,policies):
    world = Trace(seed,index,split,policies)
    event = world.find()
    row = dict(index=index,event=event)
    if event is None:
        return row
    s,r = world.sender,world.receiver
    world.w.inbox[0,r] = 0
    meals = []
    world.advance()
    record(world,1,meals)
    reply = world.last_frame['source'][s]==r
    if reply:
        world.w.inbox[0,s] = 7
    world.advance()
    record(world,2,meals)
    src = world.last_frame['source']
    inbox = world.w.inbox[0]
    recipients = [i for i,j in enumerate(src) if j==s and inbox[i]==7]
    paths,cache = {},{}
    for arm in ARMS:
        changed = edit(inbox,src,s,r,arm)
        key = changed.tobytes()
        if key not in cache:
            state = deepcopy(world)
            state.w.inbox[0] = changed
            path = list(meals)
            for tick in range(3,33):
                state.advance()
                if tick==3:
                    action = state.last_frame['act'][r]
                record(state,tick,path)
            cache[key] = dict(action=action,meals=path)
        paths[arm] = cache[key]
    row.update(reply=reply,mark=world.last_frame['sent'][s],recipients=recipients,paths=paths)
    return row


def scores(p):
    ticks = [t for t,_ in p['meals']]
    return [int(4 in ticks),sum(t<=4 for t in ticks),sum(t<=8 for t in ticks),
            len(ticks),int(1<=p['action']<=4),int(p['action']==5)]


def worker(job):
    seed,start,policies,cache = job
    path = cache/f'{seed}-{start}.json.gz'
    if not path.exists():
        print('G003-M',seed,start,flush=True)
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

    write('events.csv',['island',*EVENT,'reply','mark','recipients'],
          ([r['index']]+(r['event']+[r['reply'],r['mark'],json.dumps(r['recipients'])]
           if r['event'] else ['']*(len(EVENT)+3)) for r in rows))
    write('paths.csv',['island','arm','action3',*METRICS,'shared_tick_site'],
          ([r['index'],a,p['action'],*scores(p),json.dumps(p['meals'])]
           for r in data for a,p in r['paths'].items()))
    values = {a:np.array([scores(r['paths'][a]) for r in data]) for a in ARMS}
    table,estimates = [],[]
    for a,b in PAIRS:
        for j,k in enumerate(METRICS):
            result = estimate(list(zip(values[a][:,j],values[b][:,j])))
            estimates.append([a,b,k,*result])
            n,x,y,m,lo,hi = result
            if k=='tick4' or (a,b)==PAIRS[0]:
                table.append(f'| {a} − {b} | {k} | {m:+.4f} [{lo:+.4f}, {hi:+.4f}] |')
    write('estimates.csv','a b metric n mean_a mean_b delta lower upper'.split(),estimates)
    direct = sum(r['event'][3] in r['recipients'] for r in data)
    others = sum(any(i!=r['event'][3] for i in r['recipients']) for r in data)
    (out/'Audience.md').write_bytes(Path('Audience.md').read_bytes())
    (out/'field-note-27.md').write_text(f"""# The Garden · Field Note 27

## Who Heard It?

In [The Quiet Fourth Tick](../G003-L/field-note-26.md), the strongest
clue was a change in what the sender broadcast next. But a broadcast
can reach several neighbors. Which of them mattered?

After the original 6 went missing, we set the listener's reply to 7 if
it reached the sender. Across {len(data)} eligible encounters the sender's
next 7 reached the listener in {direct} and at least one other agent in
{others}. These groups can overlap. We changed that 7 into a 3 for the
listener, others or everyone who heard it. Mute erased it for the listener.

| Comparison | Outcome | Paired difference and 95% interval |
|---|---|---:|
{chr(10).join(table)}

The first row tests whether changing only what the listener heard helped
the pair share a harvest on tick four. A positive interval supports this
prediction. An interval containing zero leaves it unresolved. All eligible
islands count. The by rows count cumulative shared harvests. Move3 and
eat3 measure the listener's movement and harvest requests on decision three.

[Protocol](Audience.md) · [All estimates](estimates.csv) ·
[Events](events.csv) · [Replays](paths.csv)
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study first_word restless restless_study four_ticks second_knock_study rosetta return_signal_study reply_study audience_study'
    names = [p+'.py' for p in files.split()]+['Audience.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,block=BLOCK,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-M')/hashlib.sha256(meta.encode()).hexdigest()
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
