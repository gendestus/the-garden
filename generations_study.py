"""G005 · After the Founders."""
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

from commons import Commons, N, TICKS
from island_policy import PARAMETERS
from island import MOVES, SIDE, stream
from island_policy import decide
from types import SimpleNamespace
from silence_study import SOURCE

SEEDS = tuple(range(3401,3409))
COUNT, SPLIT = 64, 5010
LIFE, HORIZON, PERIOD = 512, 2048, 16
ARMS = ('free','free_cut')
FIELDS = ['occupancy','alive','births','depth','a_alive','b_alive','families','meals','joint']


def decisions(w,memory,x,y,is_b):
    """Give both policies the same slot draws, even after a slot changes lineage."""
    cells = w.observe()
    draws = [g.random(w.energy.shape) for g in w.rng[3:6]]
    view = SimpleNamespace(energy=w.energy,inbox=w.inbox)
    view.rng = [None]*3+[SimpleNamespace(random=lambda shape,d=d:d) for d in draws]
    first = decide(view,cells,memory,x,'free')
    if y is None:
        return first
    second = decide(view,cells,memory,y,'free')
    return tuple(np.where(is_b if i<2 else is_b[:,:,None],b,a)
                 for i,(a,b) in enumerate(zip(first,second)))


def births(w,memory,age,family,depth,rng):
    # Fixed draws per island and census, independent of the number of candidates.
    ranks = rng.random((len(age),N))
    directions = rng.random((len(age),4)).argsort(axis=1)
    born = np.zeros(len(age),int)
    for i in np.flatnonzero((w.energy==0).any(1) & (w.energy>=80).any(1)):
        child = int(np.flatnonzero(w.energy[i]==0)[0])
        occupied = {tuple(p) for p in w.pos[i,w.energy[i]>0]}
        for parent in ranks[i].argsort():
            if w.energy[i,parent]<80:
                continue
            for d in directions[i]:
                pos = w.pos[i,parent]+MOVES[d+1]
                if np.any(pos<0) or np.any(pos>=SIDE) or tuple(pos) in occupied:
                    continue
                w.pos[i,child] = pos
                w.energy[i,parent] -= 40
                w.energy[i,child] = 40
                age[i,child] = w.inbox[i,child] = w.lifetime[i,child] = 0
                memory[i,child] = 0
                family[i,child] = family[i,parent]
                depth[i,child] = depth[i,parent]+1
                born[i] = 1
                break
            if born[i]:
                break
    return born


def run(a,b,weights,arm):
    w = Commons(COUNT,5000,SPLIT,0)
    rng = stream(5000,SPLIT,0,88)
    memory = np.zeros((COUNT,N,13))
    age = np.zeros_like(w.energy)
    family = np.tile(np.arange(N),(COUNT,1))
    depth = np.zeros_like(age)
    total = np.zeros(COUNT,int)
    peak = np.zeros(COUNT,int)
    population = np.zeros(COUNT,int)
    history = []
    for tick in range(1,HORIZON+1):
        if w.energy.any():
            actions,marks,memory = decisions(w,memory,weights[a],weights[b] if b!=a else None,
                                             family>=N//2)
            age += w.energy>0
            w.step(actions,marks,arm)
            w.energy[age>=LIFE] = 0
            if tick%PERIOD==0:
                total += births(w,memory,age,family,depth,rng)
                peak = np.maximum(peak,depth.max(1))
        live = w.energy>0
        if tick>LIFE:
            population += live.sum(1)
        if tick%LIFE==0:
            size = live.sum(1)
            second = (live & (family>=N//2)).sum(1) if a!=b else np.zeros(COUNT,int)
            richness = [len(set(f[m])) for f,m in zip(family,live)]
            history.append(np.column_stack((population/max(tick-LIFE,1),size,total,
                peak,size-second,second,richness,w.stats['meals'],
                w.stats['tree']+w.stats['large'])))
    return np.array(history)


def worker(job):
    a,b,weights,cache = job
    dest = cache/f'{a}-{b}.npy'
    if not dest.exists():
        print('G005',a,b,flush=True)
        data = np.array([run(a,b,weights,k) for k in ARMS])
        temp = dest.with_suffix('.tmp')
        with temp.open('wb') as f:
            np.save(f,data)
        temp.replace(dest)
    data = np.load(dest,allow_pickle=False)
    if data.shape!=(2,HORIZON//LIFE,COUNT,len(FIELDS)) or not np.isfinite(data).all():
        raise ValueError('Invalid block')
    return (a,b),data


def paired(groups,j):
    # Average across founder pairs within map before estimating map uncertainty.
    return np.mean([x[j,-1,:,0]-(groups[a,a][j,-1,:,0]+groups[b,b][j,-1,:,0])/2
                    for (a,b),x in groups.items() if a!=b],axis=0)


def publish(out,groups):
    out.mkdir(parents=True,exist_ok=True)
    def write(name,header,rows):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)

    write('census.csv',['a','b','channel','tick','island',*FIELDS],
          ([a,b,k,(h+1)*LIFE,i,*row] for (a,b),x in groups.items()
           for j,k in enumerate(ARMS) for h,block in enumerate(x[j])
           for i,row in enumerate(block)))
    summary,table = [],[]
    for (a,b),x in groups.items():
        for j,k in enumerate(ARMS):
            v = x[j,-1]
            survival = (v[:,1]>0).mean()
            both = ((v[:,4]>0)&(v[:,5]>0)).mean() if a!=b else ''
            summary.append([a,b,k,*v.mean(0),survival,both])
    write('communities.csv',['a','b','channel',*FIELDS,'persist','both_policies'],summary)
    intact,cut = [paired(groups,j) for j in range(2)]
    results = []
    for label,d in [('intact',intact),('blocked',cut),('interaction',intact-cut)]:
        m = d.mean()
        h = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
        results.append([label,m,m-h,m+h])
        table.append(f'| {label} | {m:+.3f} | [{m-h:+.3f}, {m+h:+.3f}] |')
    write('contrasts.csv',['channel','mixed_minus_single','lower','upper'],results)
    _,m,lo,hi = results[0]
    verdict = ('Mixed islands supported fewer inhabitants.' if hi<0 else
               'Mixed islands supported more inhabitants.' if lo>0 else
               'The interval leaves the direction unresolved.')
    mixed = np.stack([x[0,-1] for (a,b),x in groups.items() if a!=b])
    pure = np.stack([x[0,-1] for (a,b),x in groups.items() if a==b])
    (out/'Generations.md').write_bytes(Path('Generations.md').read_bytes())
    (out/'field-note-31.md').write_text(f"""# The Garden · Field Note 31

## After the Founders

In [The Lean Season](../G004/field-note-30.md), mixed communities tended
to lose inhabitants sooner. This time every community faced the same maps.
Parents could pass energy and their controller to offspring. Every founder
was gone by decision {LIFE}.

With communication intact, single-policy islands averaged {pure[:,:,0].mean():.2f}
living inhabitants after founder turnover and mixed islands averaged
{mixed[:,:,0].mean():.2f}. {verdict}

| Channel | Mixed minus single | 95% interval across maps |
|---|---:|---:|
{chr(10).join(table)}

The first row is primary. Interaction subtracts the blocked gap from
the intact gap. The intervals describe map variation for these eight
controllers. The same founders appear in multiple pairings.

At the final census, {(mixed[:,:,1]>0).mean():.1%} of mixed islands still
had inhabitants and {((mixed[:,:,4]>0)&(mixed[:,:,5]>0)).mean():.1%} retained
both policies. These fractions include extinct islands in the denominator.
Inheritance was imposed by the simulation. No controller learned a new
policy or chose to reproduce.

[Protocol](Generations.md) · [Censuses](census.csv) ·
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study generations_study'
    names = [p+'.py' for p in files.split()]+['Generations.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,seeds=SEEDS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G005')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = [(a,b,weights,cache) for a,b in combinations_with_replacement(SEEDS,2)]
    with ProcessPoolExecutor(args.workers) as pool:
        groups = dict(pool.map(worker,jobs))
    publish(args.output,groups)
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
