"""G008 · Who Pays?"""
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

from commons import N
from granary_study import Orchard, distribute
from island_policy import PARAMETERS
from island import stream
from generations_study import decisions, births, LIFE, HORIZON, PERIOD
from silence_study import SOURCE

SEEDS = tuple(range(3401,3409))
COUNT, SPLIT = 96, 8010
# name, cost per deposit, assignment
ARMS = [('half',2,0),('half',2,1),('half',0,0),('half',0,1),
        ('half',8,0),('half',8,1),('all',2,0),('none',0,0)]
FIELDS = ['contributors','noncontributors','alive','persist','births','deposits',
          'fees','stored','used','balance','contributor_use','other_use','occupancy']


def assign(rank,mode,flip):
    if mode=='half':
        return (rank<N//2)^bool(flip)
    return np.full(rank.shape,mode=='all')


def account(w,stock,old,priority,contributes,cost,retiring=None):
    # A contributor pays from personal energy only when a positive surplus exists.
    payers = contributes & (old-1+w.gain>100)
    w.energy[payers] -= cost
    if retiring is not None:
        w.energy[retiring] = 0
    before = w.energy.copy()
    # Mask the gain only for G007's deposit calculation. Harvest already happened.
    actual = w.gain
    w.gain = np.where(contributes,actual,0)
    try:
        stored,used,_ = distribute(w,stock,np.zeros_like(stock),old,priority)
    finally:
        w.gain = actual
    own = ((w.energy-before)*contributes).sum(1)
    return payers.sum(1),stored,used,own


def run(seed,weights,mode,cost,flip):
    w = Orchard(COUNT,8000,SPLIT,0)
    rng = stream(8000,SPLIT,0,88)
    ration = stream(8000,SPLIT,0,89)
    rank = stream(8000,SPLIT,0,90).random(w.energy.shape).argsort(axis=1)
    traits = assign(rank,mode,flip)
    memory = np.zeros((COUNT,N,13))
    age = np.zeros_like(w.energy)
    family = np.tile(np.arange(N),(COUNT,1))
    depth = np.zeros_like(age)
    stock = np.zeros_like(w.ready)
    born,deposits,stored,used,own,pop = np.zeros((6,COUNT))
    history = []
    for tick in range(1,HORIZON+1):
        if w.energy.any():
            act,marks,memory = decisions(w,memory,weights[seed],None,None)
            old = w.energy.copy()
            age += old>0
            w.step(act,marks,'free')
            c = np.take_along_axis(traits,family,axis=1)
            # Charge before age retirement. Retiring agents cannot draw rations.
            retiring = age>=LIFE
            count,added,paid,taken = account(w,stock,old,ration.random(old.shape),c,cost,retiring)
            deposits += count
            stored += added
            used += paid
            own += taken
            if tick%PERIOD==0:
                born += births(w,memory,age,family,depth,rng)
        live = w.energy>0
        if tick>LIFE:
            pop += live.sum(1)
        if tick%LIFE==0:
            np.testing.assert_array_equal(stored-used,stock.sum(1))
            size = live.sum(1)
            n = (live & np.take_along_axis(traits,family,axis=1)).sum(1)
            history.append(np.column_stack((n,size-n,size,size>0,born,deposits,
                deposits*cost,stored,used,stock.sum(1),own,used-own,pop/max(1,tick-LIFE))))
    return np.array(history)


def worker(job):
    seed,weights,cache = job
    dest = cache/f'{seed}.npy'
    if not dest.exists():
        print('G008',seed,flush=True)
        data = np.array([run(seed,weights,*arm) for arm in ARMS])
        temp = dest.with_suffix('.tmp')
        with temp.open('wb') as f:
            np.save(f,data)
        temp.replace(dest)
    data = np.load(dest,allow_pickle=False)
    if data.shape!=(len(ARMS),HORIZON//LIFE,COUNT,len(FIELDS)) or not np.isfinite(data).all():
        raise ValueError('Invalid block')
    return seed,data


def publish(out,groups):
    out.mkdir(parents=True,exist_ok=True)
    def write(name,header,rows):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)

    write('census.csv',['seed','mode','cost','flip','tick','island',*FIELDS],
          ([seed,*arm,(h+1)*LIFE,i,*row] for seed,x in groups.items()
           for j,arm in enumerate(ARMS) for h,block in enumerate(x[j])
           for i,row in enumerate(block)))
    panels = [('half',2,[0,1]),('half',0,[2,3]),('half',8,[4,5]),
              ('all',2,[6]),('none',0,[7])]
    write('populations.csv',['seed','mode','cost',*FIELDS],
          ([s,mode,cost,*x[idx,-1].mean(axis=(0,1))] for s,x in groups.items()
           for mode,cost,idx in panels))
    results,table = [],[]
    for mode,cost,idx in panels:
        v = np.mean([x[idx,-1].mean(axis=0) for x in groups.values()],axis=0)
        a,b,n,p = v[:,:4].mean(0)
        if mode=='half':
            d = v[:,0]-v[:,1]
            m = d.mean()
            h = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
            results.append([cost,a,b,m,m-h,m+h])
            gap = f'{m:+.3f} [{m-h:+.3f}, {m+h:+.3f}]'
        else:
            gap = '—'
        table.append(f'| {mode} | {cost} | {a:.2f} | {b:.2f} | {p:.1%} | {gap} |')
    write('contrasts.csv','cost contributors others difference lower upper'.split(),results)
    lo,hi = results[0][-2:]
    verdict = ('Contributor lineages outnumbered the others.' if lo>0 else
               'Noncontributor lineages outnumbered contributors.' if hi<0 else
               'The interval leaves the direction unresolved.')
    (out/'Contributors.md').write_bytes(Path('Contributors.md').read_bytes())
    (out/'field-note-34.md').write_text(f"""# The Garden · Field Note 34

## Who Pays?

[The Granary](../G007/field-note-33.md) more than doubled average
post-founder population in mixed communities. This time only some
families paid to fill the store. Any hungry visitor could draw from it.

At the primary cost of two energy units per deposit, we counted living
descendants at decision 2048 across all islands. {verdict}

| Founders contributing | Fee | Contributors | Others | Inhabited | Gap and paired 95% interval |
|---|---:|---:|---:|---:|---:|
{chr(10).join(table)}

Each count is a mean per starting island. Extinction contributes two
zeros. The first row is primary. Assignments were reversed on the same
maps to give each founding slot both roles. The intervals describe map
variation across this fixed panel of eight controllers.

A lineage's contribution rule passed directly to its offspring. The
experiment measures differential persistence under those rules. It
cannot establish generosity, intent or learning.

[Protocol](Contributors.md) · [Census](census.csv) ·
[Populations](populations.csv) · [Contrasts](contrasts.csv)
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study generations_study granary_study contributors_study'
    names = [p+'.py' for p in files.split()]+['Contributors.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,seeds=SEEDS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G008')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = [(s,weights,cache) for s in SEEDS]
    with ProcessPoolExecutor(args.workers) as pool:
        groups = dict(pool.map(worker,jobs))
    publish(args.output,groups)
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
