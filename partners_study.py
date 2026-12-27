"""G003-O · Other Partners"""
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
from wild_study import select
from second_knock_study import estimate
from four_ticks import Trace
from island_policy import PARAMETERS
from restless_study import EVENT
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 2048, 221, 16
GROUPS = (3405,)
WORDS = (7,3,0)
PAIRS = ((7,3),(7,0),(0,3))
METRICS = ('shared','pair_meals','other_partner','solo','sender','listener','island_meals')


def replay(world,word):
    state = deepcopy(world)
    s,r = state.sender,state.receiver
    state.w.inbox[0,r] = word
    ledger = []
    for tick in range(1,33):
        state.advance()
        by_site = {}
        for slot,site in enumerate(state.last_frame['won']):
            if site>=0:
                by_site.setdefault(site,[]).append(slot)
        for site,winners in by_site.items():
            ledger.append([tick,site,winners])
    return ledger


def score(ledger,s,r,horizon):
    shared = other = solo = sender = listener = total = 0
    for tick,site,winners in ledger:
        if tick>horizon:
            continue
        total += len(winners)
        sender += s in winners
        listener += r in winners
        if s in winners and r in winners:
            shared += 1
        elif s in winners or r in winners:
            if len(winners)>1:
                other += 1
            else:
                solo += 1
    if sender+listener!=2*shared+other+solo:
        raise ValueError('Pair accounting mismatch')
    return [shared,sender+listener,other,solo,sender,listener,total]


def encounter(seed,index,split,policies):
    world = Trace(seed,index,split,policies)
    event = select(world,7)
    row = dict(index=index,event=event)
    if event is not None:
        row['paths'] = {str(w):replay(world,w) for w in WORDS}
    return row


def worker(job):
    seed,start,policies,cache = job
    path = cache/f'{seed}-{start}.json.gz'
    if not path.exists():
        print('G003-O',seed,start,flush=True)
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
    write('paths.csv',['island','heard','tick_site_winners'],
          ([r['index'],w,json.dumps(r['paths'][str(w)],separators=(',',':'))]
           for r in data for w in WORDS))
    estimates,table = [],[]
    for h in (32,2,4,8,16):
        values = {w:np.array([score(r['paths'][str(w)],*r['event'][2:4],h)
                              for r in data]) for w in WORDS}
        for a,b in PAIRS:
            for j,k in enumerate(METRICS):
                result = estimate(list(zip(values[a][:,j],values[b][:,j])))
                estimates.append([h,a,b,k,*result])
                n,x,y,m,lo,hi = result
                if h==32 and ((a,b)==(7,3) or k=='shared'):
                    table.append(f'| {a} vs {b} | {k} | {x:.4f} | {y:.4f} | {m:+.4f} [{lo:+.4f}, {hi:+.4f}] |')
    write('estimates.csv','through a b metric n mean_a mean_b delta lower upper'.split(),estimates)
    (out/'Partners.md').write_bytes(Path('Partners.md').read_bytes())
    (out/'field-note-29.md').write_text(f"""# The Garden · Field Note 29

## Other Partners

In [In the Wild](../G003-N/field-note-28.md), replacing a naturally
delivered 7 with 3 helped the two agents eat together on tick two.
By tick 32 the original 7 had taken the lead. Were the partners going
hungry, or finding someone else to eat with?

We replayed {len(data)} fresh encounters in 3405 where 7 arrived naturally.
One listener heard 7, 3 or silence (0). We tracked every winning group
through decision 32.

| Heard | Outcome | First mean | Second mean | Difference and paired 95% interval |
|---|---|---:|---:|---:|
{chr(10).join(table)}

The first row tests whether keeping 7 preserves more shared harvests
than substituting 3. A wholly positive interval supports that prediction.
A wholly negative one favors 3. An interval containing zero leaves it open.

Each shared harvest feeds both original partners. Add twice the shared
count to their meals with other partners and their solo meals to get
pair_meals. A third winner alongside both partners counts toward the
island total. These counts measure meals, not their energy value or
long-term survival.

[Protocol](Partners.md) · [All horizons](estimates.csv) ·
[Encounters](events.csv) · [Winner records](paths.csv)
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study first_word restless restless_study four_ticks second_knock_study rosetta return_signal_study reply_study wild_study partners_study'
    names = [p+'.py' for p in files.split()]+['Partners.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,block=BLOCK,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-O')/hashlib.sha256(meta.encode()).hexdigest()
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
