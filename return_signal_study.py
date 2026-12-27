"""G003-J · Return Signal"""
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
from first_word import route
from rosetta import probabilities
from silence import choose
from second_knock_study import estimate
from four_ticks import Trace
from island_policy import PARAMETERS
from restless_study import EVENT
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 512, 171, 16
GROUPS = (3405,3403)
FIELDS = ('send','open','delivery','actual_send','actual_delivery','reply',
          'sender_live','receiver_live','inbox','listener_sent','distance')
METRICS = FIELDS[:8] + ('voice_part','route_part','inbox_part','other_part')


def probability(state, word):
    w,s = state.w,state.sender
    if w.energy[0,s]<=0:
        return 0.
    inbox = w.inbox.copy()
    inbox[0,s] = word
    p = probabilities(state.controllers[0],w.observe(),w.energy,inbox,state.memory)
    return float(p[0,s,6+state.target])


def probe(state):
    # In this one step speech is free. Forcing the sender to speak cannot
    # change actions, other speakers, priority draws or listener survival.
    state = deepcopy(state)
    w,s,r = state.w,state.sender,state.receiver
    action,marks,_ = choose(w,state.memory,*state.controllers)
    marks[0,s] = state.target
    source,raw = route(w,marks,state.tie.random((1,w.energy.size,w.energy.size)))
    w.step(action,marks,'free')
    if not np.array_equal(w.inbox,np.where(w.energy>0,raw,0)):
        raise ValueError('Routing disagrees with environment')
    return int(source[0,r]==s and w.inbox[0,r]==state.target)


def decompose(a,b,ab,ba):
    # a = intact, b = erased. ab uses intact scene and erased inbox.
    voice = (b['send']-a['send'])*(a['open']+b['open'])/2
    routing = (b['open']-a['open'])*(a['send']+b['send'])/2
    inbox = ((ab-a['send'])+(b['send']-ba))/2
    return dict(voice_part=voice,route_part=routing,inbox_part=inbox,
                other_part=b['send']-a['send']-inbox)


def measure(state):
    s,r,w = state.sender,state.receiver,state.w
    inbox = int(w.inbox[0,s])
    last = state.last_frame
    p = probability(state,inbox)
    gate = probe(state)
    result = dict(send=p,open=gate,delivery=p*gate,
                  reply=int(last['source'][s]==r),sender_live=int(w.energy[0,s]>0),
                  receiver_live=int(w.energy[0,r]>0),inbox=inbox,
                  listener_sent=last['sent'][r],
                  distance=int(abs(w.pos[0,s]-w.pos[0,r]).sum()))
    copy = deepcopy(state)
    copy.advance()
    sent = int(copy.last_frame['sent'][s]==state.target)
    delivered = int(copy.last_frame['source'][r]==s and copy.w.inbox[0,r]==state.target)
    if sent*gate!=delivered:
        raise ValueError('Observed delivery disagrees with forced channel')
    return dict(result,actual_send=sent,actual_delivery=delivered)


def compare(world):
    a,b = deepcopy(world),deepcopy(world)
    b.w.inbox[0,b.receiver] = 0
    a.advance()
    b.advance()
    s = world.sender
    if a.last_frame['sent'][s]!=b.last_frame['sent'][s] or not np.array_equal(
            a.memory[0,s],b.memory[0,s]):
        raise ValueError('Sender changed before feedback was possible')
    x,y = measure(a),measure(b)
    ab,ba = probability(a,y['inbox']),probability(b,x['inbox'])
    parts = decompose(x,y,ab,ba)
    return dict(intact=x,erased=y,ab=ab,ba=ba,parts=parts)


def encounter(seed,index,split,policies):
    world = Trace(seed,index,split,policies)
    event = world.find()
    row = dict(index=index,event=event)
    if event is not None:
        row.update(compare(world))
    return row


def worker(job):
    seed,start,policies,cache = job
    path = cache/f'{seed}-{start}.json.gz'
    if not path.exists():
        print('G003-J',seed,start,flush=True)
        temp = path.with_suffix('.tmp')
        with gzip.open(temp,'wt',encoding='utf8',compresslevel=2) as f:
            for i in range(start,min(start+BLOCK,COUNT)):
                record = encounter(seed,i,SPLIT,policies)
                f.write(json.dumps(record,separators=(',',':'))+'\n')
        temp.replace(path)
    return path


def publish(out,groups):
    out.mkdir(parents=True,exist_ok=True)
    events,records,estimates,table = [],[],[],[]
    for seed,rows in groups.items():
        if [row['index'] for row in rows]!=list(range(COUNT)):
            raise ValueError('Incomplete island sequence')
        data = []
        for row in rows:
            key = [seed,row['index']]
            events.append(key+(row['event'] or ['']*len(EVENT)))
            if row['event'] is None:
                continue
            data.append(row)
            records.append(key+[row[a][k] for a in ('intact','erased') for k in FIELDS]
                           +[row['ab'],row['ba']]+[row['parts'][k] for k in METRICS[-4:]])
        if len(data)<2:
            raise ValueError('Too few eligible islands')
        for metric in METRICS:
            part = metric in METRICS[-4:]
            values = [(d['parts'][metric],0.) if part else
                      (d['erased'][metric],d['intact'][metric]) for d in data]
            n,x,y,m,lo,hi = estimate(values)
            estimates.append([seed,metric,n,'' if part else x,'' if part else y,m,lo,hi])
            if metric in ('send','delivery','voice_part','route_part','inbox_part','other_part'):
                table.append(f'| {seed} | {metric} | {n} | {m:+.4f} [{lo:+.4f}, {hi:+.4f}] |')

    def write(name,header,rows):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(['population',*header])
            writer.writerows(rows)

    write('events.csv',['island',*EVENT],events)
    write('probes.csv',['island',*[f'{a}_{k}' for a in ('intact','erased') for k in FIELDS],
                        'ab','ba',*METRICS[-4:]],records)
    write('estimates.csv','metric n erased intact delta lower upper'.split(),estimates)
    (out/'ReturnSignal.md').write_bytes(Path('ReturnSignal.md').read_bytes())
    (out/'field-note-24.md').write_text(f"""# The Garden · Field Note 24

## Return Signal

In [The Second Knock](../G003-I/field-note-23.md), losing the first
delivery in 3405 led to 58 repeat deliveries at decision three instead
of 13. Did the sender become more likely to speak again, or was the
listener simply easier to reach?

We erased the first mark in one of two matched worlds. At the earliest
decision where feedback could affect the sender, we measured the chance
of sending the same mark again. We also forced a broadcast in a separate
copy to see whether it would reach the original listener.

| Population | Measure | Islands | Erased minus intact, paired 95% interval |
|---|---|---:|---:|
{chr(10).join(table)}

Read **send in 3405** first. A wholly positive interval supports increased
broadcasting after loss. An interval spanning zero leaves that unresolved.
Multiply by 100 for percentage points.

Two different sums explain the results. The voice and route parts add to
delivery. The inbox and other parts add to send. The inbox swap includes
messages from anyone. Other changes include the visible scene and energy.
Neither comparison establishes awareness of a missed message.

[Protocol](ReturnSignal.md) · [Estimates](estimates.csv) ·
[Encounters](events.csv) · [Paired probes](probes.csv)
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
    files = 'island island_policy signaling commons silence silence_study first_word restless restless_study four_ticks second_knock_study rosetta return_signal_study'
    names = [p+'.py' for p in files.split()]+['ReturnSignal.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,block=BLOCK,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-J')/hashlib.sha256(meta.encode()).hexdigest()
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
