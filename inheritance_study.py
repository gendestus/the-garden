"""G009 · A Changing Inheritance"""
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
from granary_study import Orchard
from contributors_study import account
from island_policy import PARAMETERS
from island import stream
from generations_study import decisions, births, LIFE, HORIZON, PERIOD
from silence_study import SOURCE

SEEDS = tuple(range(3401,3409))
COUNT, SPLIT = 96, 9010
ARMS = [('evolve',2),('evolve',0),('evolve',8),('fixed',2)]
FIELDS = 'expressed neutral excess alive persist births deposits fees stored used balance'.split()


def mutate(traits, newborn, draws):
    # births creates at most one child per island per period.
    rows,slots = np.where(newborn)
    step = (draws < .2).astype(int) - (draws >= .8).astype(int)
    traits[rows,slots] = np.clip(traits[rows,slots]+step[rows],0,4)


def run(seed,weights,mode,cost):
    w = Orchard(COUNT,9000,SPLIT,0)
    rng,ration,choice,mutation = [stream(9000,SPLIT,0,k) for k in (88,89,90,91)]
    traits = np.full((COUNT,N,2),2,dtype=int)
    memory = np.zeros((COUNT,N,13))
    age = np.zeros_like(w.energy)
    depth = np.zeros_like(age)
    stock = np.zeros_like(w.ready)
    born,deposits,stored,used = np.zeros((4,COUNT))
    history = []
    for tick in range(1,HORIZON+1):
        if w.energy.any():
            act,marks,memory = decisions(w,memory,weights[seed],None,None)
            old = w.energy.copy()
            age += old>0
            w.step(act,marks,'free')
            c = choice.random(old.shape)<traits[:,:,0]/4
            count,added,paid,_ = account(w,stock,old,ration.random(old.shape),c,cost,age>=LIFE)
            deposits += count
            stored += added
            used += paid
            if tick%PERIOD==0:
                vacant = w.energy==0
                born += births(w,memory,age,traits,depth,rng)
                if mode=='evolve':
                    mutate(traits,vacant & (w.energy>0),mutation.random((COUNT,2)))
        if tick%LIFE==0:
            np.testing.assert_array_equal(stored-used,stock.sum(1))
            live = w.energy>0
            size = live.sum(1)
            a,b = (traits*live[...,None]).sum(1).T/4
            history.append(np.column_stack((a,b,(a-b)/N,size,size>0,born,deposits,
                                            deposits*cost,stored,used,stock.sum(1))))
    return np.array(history)


def worker(job):
    seed,weights,cache = job
    dest = cache/f'{seed}.npy'
    if not dest.exists():
        print('G009',seed,flush=True)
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

    write('census.csv',['seed','mode','cost','tick','island',*FIELDS],
          ([seed,*arm,(h+1)*LIFE,i,*row] for seed,x in groups.items()
           for j,arm in enumerate(ARMS) for h,block in enumerate(x[j])
           for i,row in enumerate(block)))
    write('populations.csv',['seed','mode','cost',*FIELDS],
          ([s,*arm,*x[j,-1].mean(0)] for s,x in groups.items()
           for j,arm in enumerate(ARMS)))
    results,table = [],[]
    for j,(mode,cost) in enumerate(ARMS):
        v = np.mean([x[j,-1] for x in groups.values()],axis=0)
        a,b,m,n,p = v[:,:5].mean(0)
        h = t.ppf(.975,len(v)-1)*v[:,2].std(ddof=1)/np.sqrt(len(v))
        results.append([mode,cost,m,m-h,m+h,n,p])
        shares = f'{a/n:.2%} | {b/n:.2%}' if n else '— | —'
        table.append(f'| {mode} | {cost} | {shares} | {n:.2f} | {p:.1%} | '
                     f'{m:+.4f} [{m-h:+.4f}, {m+h:+.4f}] |')
    write('contrasts.csv','mode cost excess lower upper alive persist'.split(),results)
    lo,hi = results[0][3:5]
    verdict = ('The contribution trait exceeded its neutral counterpart.' if lo>0 else
               'The contribution trait fell below its neutral counterpart.' if hi<0 else
               'The interval leaves the direction unresolved.')
    (out/'Inheritance.md').write_bytes(Path('Inheritance.md').read_bytes())
    (out/'field-note-35.md').write_text(f"""# The Garden · Field Note 35

## A Changing Inheritance

[Who Pays?](../G008/field-note-34.md) gave some families a permanent duty
to stock the granary. Here every founder began with a coin flip. A child
could inherit slightly different odds. A second trait followed the same
family tree and had no effect on deposits.

At decision 2048, with a fee of two, how far apart had the traits moved?
{verdict}

| Inheritance | Fee | Contribution odds | Neutral | Living | Inhabited | Excess per founder slot and 95% interval |
|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(table)}

The first row is primary. Odds average over living individuals. Living
counts average over starting islands. Excess sums individual differences
and divides by founding capacity, so an empty island contributes zero.
Intervals describe variation across maps for eight fixed controllers.

Larger communities have more influence on excess. A shift could reflect
which islands persisted, competition within them, or both. The controllers
never trained here. The experiment tests an inherited rule and cannot
establish intent.

[Protocol](Inheritance.md) · [Census](census.csv) ·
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study generations_study granary_study contributors_study inheritance_study'
    names = [p+'.py' for p in files.split()]+['Inheritance.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,seeds=SEEDS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G009')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = [(s,weights,cache) for s in SEEDS]
    with ProcessPoolExecutor(args.workers) as pool:
        groups = dict(pool.map(worker,jobs))
    publish(args.output,groups)
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
