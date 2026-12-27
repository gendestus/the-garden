"""G003-L · The Quiet Fourth Tick"""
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
from silence import choose
from reply_study import record
from second_knock_study import estimate
from four_ticks import Trace
from island_policy import PARAMETERS
from restless_study import EVENT
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 1536, 191, 16
GROUPS = (3405,)
# Each set bit takes that component from the silent reply.
BITS = {'action':1,'broadcast':2,'memory':4}
METRICS = ('by8','tick4','by4','by32')


def decision(base, word):
    state = deepcopy(base)
    if base.last_frame['source'][base.sender]==base.receiver:
        state.w.inbox[0,base.sender] = word
    return state,choose(state.w,state.memory,*state.controllers)


def hybrid(state,seven,quiet,mask):
    """Start after the matched draws. Only the sender's outputs may differ."""
    replay = deepcopy(state)
    w,s,r = replay.w,replay.sender,replay.receiver
    actions,marks,replay.memory = [np.copy((quiet if mask & bit else seven)[i])
                                   for i,bit in enumerate(BITS.values())]
    meals = []
    record(replay,1,meals)
    old = w.energy[0].copy()
    site = w.zone[0,w.flat(w.pos[0])]
    # Match Trace's independent routing observer before resuming at tick 3.
    replay.tie.random((1,old.size,old.size))
    w.step(actions,marks,'free')
    won = (old>0) & (w.energy[0]>old-1)
    if won[s] and won[r] and site[s]==site[r]:
        meals.append([2,int(site[s])])
    for tick in range(3,33):
        replay.advance()
        record(replay,tick,meals)
    return meals


def factorial(world):
    base = deepcopy(world)
    s,r = base.sender,base.receiver
    base.w.inbox[0,r] = 0
    base.advance()
    state,seven = decision(base,7)
    _,quiet = decision(base,0)
    changed = 0
    for bit,x,y in zip(BITS.values(),seven,quiet):
        if not np.array_equal(np.delete(x,s,axis=1),np.delete(y,s,axis=1)):
            raise ValueError('Reply changed another agent before broadcast')
        if not np.array_equal(x,y):
            changed |= bit
    cache,paths = {},[]
    for mask in range(8):
        key = mask & changed
        if key not in cache:
            cache[key] = hybrid(state,seven,quiet,key)
        paths.append(cache[key])
    return dict(reply=base.last_frame['source'][s]==r,raw=int(base.w.inbox[0,s]),
                actions=[int(v[0][0,s]) for v in (seven,quiet)],
                marks=[int(v[1][0,s]) for v in (seven,quiet)],paths=paths)


def encounter(seed,index,split,policies):
    world = Trace(seed,index,split,policies)
    event = world.find()
    row = dict(index=index,event=event)
    if event is not None:
        row.update(factorial(world))
    return row


def outcomes(path):
    return [sum(i<=8 for i,_ in path),sum(i==4 for i,_ in path),
            sum(i<=4 for i,_ in path),len(path)]


def contributions(v):
    """Average each switch over all six orders (Shapley decomposition)."""
    return {name:sum((v[m|bit]-v[m])*(1/6 if m.bit_count()==1 else 1/3)
                     for m in range(8) if not m & bit)
            for name,bit in BITS.items()}


def worker(job):
    seed,start,policies,cache = job
    path = cache/f'{seed}-{start}.json.gz'
    if not path.exists():
        print('G003-L',seed,start,flush=True)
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
    write('paths.csv',['island','reply','raw','mask','action','mark',*METRICS,'shared_tick_site'],
          ([r['index'],r['reply'],r['raw'],m,r['actions'][m&1],r['marks'][(m>>1)&1],
            *outcomes(p),json.dumps(p)] for r in data for m,p in enumerate(r['paths'])))
    scores = np.asarray([[outcomes(p) for p in r['paths']] for r in data],float)
    table,estimates = [],[]
    for j,metric in enumerate(METRICS):
        v = scores[:,:,j].T
        parts = contributions(v)
        np.testing.assert_allclose(sum(parts.values()),v[7]-v[0],atol=1e-12)
        contrasts = {'quiet_minus_seven':(v[7],v[0])}
        contrasts.update({k:(x,np.zeros_like(x)) for k,x in parts.items()})
        for name,bit in BITS.items():
            contrasts[name+'_alone'] = v[bit],v[0]
            contrasts[name+'_last'] = v[7],v[7-bit]
        for name,(x,y) in contrasts.items():
            n,a,b,d,lo,hi = estimate(list(zip(x,y)))
            estimates.append([metric,name,n,'' if name in parts else a,
                              '' if name in parts else b,d,lo,hi])
            if name in parts or name=='quiet_minus_seven':
                table.append(f'| {metric} | {name} | {d:+.4f} [{lo:+.4f}, {hi:+.4f}] |')
    write('estimates.csv','metric contrast n mean_a mean_b delta lower upper'.split(),estimates)
    (out/'Quiet.md').write_bytes(Path('Quiet.md').read_bytes())
    (out/'field-note-26.md').write_text(f"""# The Garden · Field Note 26

## The Quiet Fourth Tick

In [The Reply](../G003-K/field-note-25.md), silence produced 148 shared
harvests on the fourth tick after a missed message. Reply 7 produced 48.
By tick 32 the cumulative difference had almost disappeared.

We returned to 3405 with {len(data)} fresh encounters. After erasing
the first 6, we changed the reply only when it reached the sender
({sum(r['reply'] for r in data)} encounters). We tried every combination
of three things the reply could change at the sender's next decision —
its action, its broadcast and the memory it carried forward.

| Window | Change | Shared harvests per encounter, paired 95% interval |
|---|---|---:|
{chr(10).join(table)}

Read **by8, quiet_minus_seven** first. An interval wholly above zero
supports an early advantage for silence. One crossing zero leaves the
advantage unresolved. Tick4 counts only that decision. By4, by8 and
by32 count all shared harvests through the indicated decision.

The three contributions sum to the overall difference before rounding.
They average over every order of switching from 7 to silence. Opposite
signs indicate effects working against each other. The hybrid decisions
are experimental interventions. They cannot establish what a mark means.

[Protocol](Quiet.md) · [Estimates](estimates.csv) ·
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study first_word restless restless_study four_ticks second_knock_study rosetta return_signal_study reply_study quiet_study'
    names = [p+'.py' for p in files.split()]+['Quiet.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,block=BLOCK,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-L')/hashlib.sha256(meta.encode()).hexdigest()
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
