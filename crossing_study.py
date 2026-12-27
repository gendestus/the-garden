"""G006 · The Crossing."""
import argparse
import csv
import hashlib
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations_with_replacement
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import t

from commons import Commons, N
from island_policy import PARAMETERS
from island import stream
from generations_study import decisions, births, LIFE, HORIZON, PERIOD
from silence_study import SOURCE

SEEDS = tuple(range(3401,3409))
COUNT, SPLIT = 48, 6010
ARMS = ('closed','crossing')
FIELDS = ['occupied','population','donor_live','recipient_live','donor_size',
          'recipient_size','both_origins','moves','joint','meals','migrant_line','local_line','repopulated']


def transfer(w,memory,age,family,depth,donor,recipient,rng):
    """Move two randomly chosen residents together to adjacent free cells."""
    people = rng.permutation(np.flatnonzero(w.energy[donor]>0))[:2]
    slots = np.flatnonzero(w.energy[recipient]==0)[:2]
    occupied = {tuple(p) for p in w.pos[recipient,w.energy[recipient]>0]}
    for index in rng.permutation(18*17):
        i,j = divmod(int(index),17)
        home = [(7+i,7+j),(7+i,8+j)]
        if not occupied.intersection(home):
            break
    else:
        raise ValueError('No landing space')
    for array in (w.energy,w.inbox,w.lifetime,memory,age,family,depth):
        array[recipient,slots] = array[donor,people]
        array[donor,people] = 0
    w.pos[recipient,slots] = home
    w.inbox[recipient,slots] = 0


def run(a,b,weights,arm):
    # Consecutive rows form an archipelago. Alternate founder assignment by map.
    w = Commons(2*COUNT,6000,SPLIT,0)
    rng = stream(6000,SPLIT,0,88)
    memory = np.zeros((2*COUNT,N,13))
    age = np.zeros_like(w.energy)
    family = np.tile(np.arange(N),(2*COUNT,1))
    origin = (np.arange(2*COUNT)%2) ^ (np.arange(2*COUNT)//2%2)
    family[origin==1] += N
    depth = np.zeros_like(age)
    donor = 2*np.arange(COUNT)
    recipient = donor+1
    moves = np.zeros(COUNT,int)
    history = []
    for tick in range(1,HORIZON+1):
        if w.energy.any():
            act,marks,memory = decisions(w,memory,weights[a],weights[b] if a!=b else None,
                                         family>=N)
            age += w.energy>0
            w.step(act,marks,'free')
            w.energy[age>=LIFE] = 0
            if tick%PERIOD==0:
                births(w,memory,age,family,depth,rng)
        if tick%LIFE:
            continue
        live = w.energy>0
        size = live.sum(1)
        if tick==LIFE:
            donor += (size[recipient]>size[donor]).astype(int)
            recipient = donor^1
        d,r = size[donor],size[recipient]
        local = (family[recipient]>=N)==origin[recipient,None]
        if tick==LIFE:
            empty = r==0
        both = ((live & (family<N)).any(1) & (live & (family>=N)).any(1))
        joint = w.stats['tree']+w.stats['large']
        history.append(np.column_stack(((d>0).astype(int)+(r>0),d+r,d>0,r>0,d,r,
            both.reshape(COUNT,2).sum(1),moves.copy(),joint.reshape(COUNT,2).sum(1),
            w.stats['meals'].reshape(COUNT,2).sum(1),
            (live[recipient] & ~local).sum(1),(live[recipient] & local).sum(1),
            empty & (r>0))))
        if tick==LIFE and arm=='crossing':
            for i in np.flatnonzero(d-r>=4):
                transfer(w,memory,age,family,depth,donor[i],recipient[i],
                         stream(6000,SPLIT,int(i),89))
                moves[i] = 2
    return np.array(history)


def worker(job):
    a,b,weights,cache = job
    dest = cache/f'{a}-{b}.npy'
    if not dest.exists():
        print('G006',a,b,flush=True)
        data = np.array([run(a,b,weights,k) for k in ARMS])
        temp = dest.with_suffix('.tmp')
        with temp.open('wb') as f:
            np.save(f,data)
        temp.replace(dest)
    data = np.load(dest,allow_pickle=False)
    if data.shape!=(2,HORIZON//LIFE,COUNT,len(FIELDS)) or not np.isfinite(data).all():
        raise ValueError('Invalid block')
    np.testing.assert_array_equal(data[0,0],data[1,0])
    return (a,b),data


def publish(out,groups):
    out.mkdir(parents=True,exist_ok=True)
    def write(name,header,rows):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)

    write('census.csv',['a','b','arm','tick','region',*FIELDS],
          ([a,b,k,(h+1)*LIFE,i,*row] for (a,b),x in groups.items()
           for j,k in enumerate(ARMS) for h,block in enumerate(x[j])
           for i,row in enumerate(block)))
    write('communities.csv',['a','b','arm',*FIELDS],
          ([a,b,k,*x[j,-1].mean(0)] for (a,b),x in groups.items()
           for j,k in enumerate(ARMS)))
    estimates,table = [],[]
    for same in (False,True):
        panel = 'same' if same else 'different'
        mean = np.mean([x for (a,b),x in groups.items() if (a==b)==same],axis=0)
        for h in (3,2,1):
            for j,field in enumerate(FIELDS):
                closed,crossed = mean[:,h,:,j]
                d = crossed-closed
                half = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
                m = d.mean()
                estimates.append([panel,(h+1)*LIFE,field,crossed.mean(),closed.mean(),m,m-half,m+half])
                if h==3 and j<4:
                    table.append(f'| {panel} | {field} | {crossed.mean():.3f} | {closed.mean():.3f} | {m:+.3f} [{m-half:+.3f}, {m+half:+.3f}] |')
    write('contrasts.csv','policies tick metric crossing closed delta lower upper'.split(),estimates)
    lo,hi = estimates[0][-2:]
    verdict = ('More islands remained occupied after the crossing.' if lo>0 else
               'Fewer islands remained occupied after the crossing.' if hi<0 else
               'The interval leaves the effect on occupied islands unresolved.')
    (out/'Crossing.md').write_bytes(Path('Crossing.md').read_bytes())
    (out/'field-note-32.md').write_text(f"""# The Garden · Field Note 32

## The Crossing

In [After the Founders](../G005/field-note-31.md), only 14 of 1,792
mixed islands with working communication retained both policies at the
last census. This time we started the populations on separate islands.
After the founders died, we opened a route once. Where one island had at
least four more residents, two people moved to the smaller community.

{verdict}

| Starting policies | Outcome | Route open | Closed | Change and paired 95% interval |
|---|---|---:|---:|---:|
{chr(10).join(table)}

The first row counts occupied islands per region out of two at decision
2048. Population counts all living residents. Donor and recipient live
are the fractions of regions where each side survived, including regions
without a transfer. The destination may already have been empty.
By this census every migrant has passed the lifespan limit. Any surviving
migrant lineage persists through descendants.

[Protocol](Crossing.md) · [Census](census.csv) ·
[Communities](communities.csv) · [Contrasts](contrasts.csv)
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
    weights = {s:np.asarray(policies[f'{s}-joint']['2048']) for s in SEEDS}
    if any(x.shape!=(PARAMETERS,) or not np.isfinite(x).all() for x in weights.values()):
        raise ValueError('Invalid policy')
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study generations_study crossing_study'
    names = [p+'.py' for p in files.split()]+['Crossing.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,seeds=SEEDS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G006')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = [(a,b,weights,cache) for a,b in combinations_with_replacement(SEEDS,2)]
    with ProcessPoolExecutor(args.workers) as pool:
        groups = dict(pool.map(worker,jobs))
    publish(args.output,groups)
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
