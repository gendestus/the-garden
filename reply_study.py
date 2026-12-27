"""G003-K · The Reply"""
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
from return_signal_study import probability
from second_knock_study import estimate
from four_ticks import Trace
from island_policy import PARAMETERS
from restless_study import EVENT
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 1536, 181, 16
GROUPS = (3405,)
FIRST = ('erased','intact')
WORDS = {'natural':None,'three':3,'seven':7,'quiet':0}
PAIRS = [('seven','three'),('seven_cut','three_cut'),('seven','quiet'),
         ('three','quiet'),('natural','quiet')]
METRICS = ('send_probability','sent','arrived','heard','by4','by8','by32')


def record(state,tick,meals):
    won = state.last_frame['won']
    s,r = state.sender,state.receiver
    if won[s]>=0 and won[s]==won[r]:
        meals.append([tick,won[s]])


def finish(after_two, meals, cut):
    state = deepcopy(after_two)
    if cut:
        state.w.inbox[0,state.receiver] = 0
    result = list(meals)
    for tick in range(3,33):
        state.advance()
        record(state,tick,result)
    return result


def branches(world, first):
    base = deepcopy(world)
    s,r = base.sender,base.receiver
    if first=='erased':
        base.w.inbox[0,r] = 0
    base.advance()
    reply = base.last_frame['source'][s]==r
    raw = int(base.w.inbox[0,s])
    paths,cache = {},{}
    for name,word in WORDS.items():
        heard = word if reply and word is not None else raw
        if heard not in cache:
            state = deepcopy(base)
            state.w.inbox[0,s] = heard
            meals = []
            record(state,1,meals)
            p = probability(state,heard)
            state.advance()
            record(state,2,meals)
            sent = int(state.last_frame['sent'][s]==state.target)
            arrived = int(state.last_frame['source'][r]==s and
                          state.w.inbox[0,r]==state.target)
            normal = finish(state,meals,False)
            cut = finish(state,meals,True) if arrived else normal
            cache[heard] = (p,sent,arrived,normal,cut)
        p,sent,arrived,normal,cut = cache[heard]
        item = dict(inbox=heard,send_probability=p,sent=sent,arrived=arrived,
                    heard=arrived,meals=normal)
        paths[name] = item
        if word in (3,7):
            paths[name+'_cut'] = dict(item,heard=0,meals=cut)
    return dict(reply=reply,raw=raw,listener_sent=base.last_frame['sent'][r],paths=paths)


def encounter(seed,index,split,policies):
    world = Trace(seed,index,split,policies)
    event = world.find()
    row = dict(index=index,event=event)
    if event is not None:
        row.update({arm:branches(world,arm) for arm in FIRST})
    return row


def score(path,metric):
    if metric.startswith('by'):
        return sum(t<=int(metric[2:]) for t,_ in path['meals'])
    return path[metric]


def gap(row,first,metric,cut=False):
    paths = row[first]['paths']
    suffix = '_cut' if cut else ''
    return score(paths['seven'+suffix],metric)-score(paths['three'+suffix],metric)


def worker(job):
    seed,start,policies,cache = job
    path = cache/f'{seed}-{start}.json.gz'
    if not path.exists():
        print('G003-K',seed,start,flush=True)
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

    write('events.csv',['island',*EVENT],
          ([r['index'],*(r['event'] or ['']*len(EVENT))] for r in rows))
    write('paths.csv',['island','first','reply','raw','listener_sent','arm','inbox',
                       *METRICS,'shared_tick_site'],
          ([r['index'],first,r[first]['reply'],r[first]['raw'],r[first]['listener_sent'],
            arm,path['inbox'],*[score(path,k) for k in METRICS],json.dumps(path['meals'])]
           for r in data for first in FIRST for arm,path in r[first]['paths'].items()))
    estimates,table = [],[]
    for first in FIRST:
        for metric in METRICS:
            for a,b in PAIRS:
                vals = [(score(r[first]['paths'][a],metric),score(r[first]['paths'][b],metric))
                        for r in data]
                res = estimate(vals)
                estimates.append([first,a,b,metric,*res])
                if a=='seven' and b=='three' and metric in ('send_probability','heard','by8','by32'):
                    n,x,y,m,lo,hi = res
                    table.append(f'| {first} | {metric} | {x:.4f} | {y:.4f} | {m:+.4f} [{lo:+.4f}, {hi:+.4f}] |')
            if metric.startswith('by'):
                res = estimate([(gap(r,first,metric),gap(r,first,metric,True)) for r in data])
                estimates.append([first,'gap','gap_cut',metric,*res])
                if metric=='by8':
                    n,x,y,m,lo,hi = res
                    table.append(f'| {first} | by8 gap lost on cut | — | — | {m:+.4f} [{lo:+.4f}, {hi:+.4f}] |')
    for metric in METRICS:
        res = estimate([(gap(r,'erased',metric),gap(r,'intact',metric)) for r in data])
        estimates.append(['interaction','erased_gap','intact_gap',metric,*res])
    write('estimates.csv','first a b metric n mean_a mean_b delta lower upper'.split(),estimates)
    replies = [sum(r[k]['reply'] for r in data) for k in FIRST]
    (out/'Reply.md').write_bytes(Path('Reply.md').read_bytes())
    (out/'field-note-25.md').write_text(f"""# The Garden · Field Note 25

## The Reply

In [Return Signal](../G003-J/field-note-24.md), a missed message often
changed the listener's reply from 3 to 7. Would changing just that reply
make it easier for the same pair to eat together?

We replayed {len(data)} encounters in 3405. The listener reached the
original sender at the next decision in {replies[0]} erased and {replies[1]}
intact encounters. We changed only replies that reached the sender.
All eligible encounters count, including those with no reply.

| First mark 6 | Outcome | Reply 7 | Reply 3 | Difference and paired 95% interval |
|---|---|---:|---:|---:|
{chr(10).join(table)}

Read **erased, by8** first. A wholly positive interval supports a shared
harvest advantage for reply 7 after loss. A wholly negative interval favors
3. An interval including zero leaves the advantage unresolved.

The first two measures track sending another 6 and hearing it. The by8 and
by32 rows count shared harvests. The gap lost on cut measures how much of
the by8 difference disappears when we intercept just that next 6 on its
way back to the listener. The gap can also grow. A useful exchange alone
cannot tell us whether either agent understands message loss.

[Protocol](Reply.md) · [All estimates](estimates.csv) ·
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
    files = 'island island_policy signaling commons silence silence_study first_word restless restless_study four_ticks second_knock_study rosetta return_signal_study reply_study'
    names = [p+'.py' for p in files.split()]+['Reply.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,block=BLOCK,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-K')/hashlib.sha256(meta.encode()).hexdigest()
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
