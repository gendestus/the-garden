"""G007 · The Granary."""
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
COUNT, SPLIT = 48, 7010
ARMS = ('discard','keep','clear','scatter')
FIELDS = ['occupancy','alive','persist','births','families','stored','used','removed','balance','legacy_used']


class Orchard(Commons):
    def harvest(self,actions,alive,priority):
        self.gain = super().harvest(actions,alive,priority)
        return self.gain


def distribute(w,stock,legacy,old,priority):
    """After normal harvest and mortality, serve one visitor per site from prior stock."""
    site = w.zone[w.rows,w.flat(w.pos)]
    eligible = (site>=0) & (w.energy>0) & (w.energy<=24) & (stock[w.rows,site]>0)
    rows,slots = np.where(eligible)
    if len(rows):
        keys = rows*stock.shape[1]+site[rows,slots]
        order = priority[rows,slots].argsort()
        _,first = np.unique(keys[order],return_index=True)
        rows,slots = rows[order[first]],slots[order[first]]
    locations = rows,site[rows,slots]
    paid = np.minimum(24,stock[locations])
    inherited = np.minimum(paid,legacy[locations])
    stock[locations] -= paid
    legacy[locations] -= inherited
    w.energy[rows,slots] += paid
    # Free speech costs zero. Only harvest gains above the personal cap are stored.
    overflow = np.maximum(0,old-1+w.gain-100)
    i,j = np.where(overflow>0)
    np.add.at(stock,(i,site[i,j]),overflow[i,j])
    return (overflow.sum(1),np.bincount(rows,paid,minlength=len(stock)),
            np.bincount(rows,inherited,minlength=len(stock)))


def run(a,b,weights,arm):
    w = Orchard(COUNT,7000,SPLIT,0)
    rng = stream(7000,SPLIT,0,88)
    ration = stream(7000,SPLIT,0,89)
    memory = np.zeros((COUNT,N,13))
    age = np.zeros_like(w.energy)
    family = np.tile(np.arange(N),(COUNT,1))
    depth = np.zeros_like(age)
    stock = np.zeros_like(w.ready)
    legacy = stock.copy()
    born,stored,used,removed,inherited,pop = np.zeros((6,COUNT))
    history = []
    for tick in range(1,HORIZON+1):
        if w.energy.any():
            act,marks,memory = decisions(w,memory,weights[a],weights[b] if a!=b else None,
                                         family>=N//2)
            old = w.energy.copy()
            age += old>0
            w.step(act,marks,'free')
            w.energy[age>=LIFE] = 0
            if arm!='discard':
                added,paid,prior = distribute(w,stock,legacy,old,ration.random(old.shape))
                stored += added
                used += paid
                inherited += prior
            if tick%PERIOD==0:
                born += births(w,memory,age,family,depth,rng)
        if tick==LIFE:
            if arm=='clear':
                removed += stock.sum(1)
                stock.fill(0)
            elif arm=='scatter':
                order = stream(7000,SPLIT,0,90).random(stock.shape).argsort(axis=1)
                stock = np.take_along_axis(stock,order,axis=1)
            legacy = stock.copy()
        live = w.energy>0
        if tick>LIFE:
            pop += live.sum(1)
        if tick%LIFE==0:
            np.testing.assert_array_equal(stored-used-removed,stock.sum(1))
            richness = [len(set(f[m])) for f,m in zip(family,live)]
            history.append(np.column_stack((pop/max(1,tick-LIFE),live.sum(1),live.any(1),
                born,richness,stored,used,removed,stock.sum(1),inherited)))
    return np.array(history)


def worker(job):
    a,b,weights,cache = job
    dest = cache/f'{a}-{b}.npy'
    if not dest.exists():
        print('G007',a,b,flush=True)
        data = np.array([run(a,b,weights,k) for k in ARMS])
        temp = dest.with_suffix('.tmp')
        with temp.open('wb') as f:
            np.save(f,data)
        temp.replace(dest)
    data = np.load(dest,allow_pickle=False)
    if data.shape!=(len(ARMS),HORIZON//LIFE,COUNT,len(FIELDS)) or not np.isfinite(data).all():
        raise ValueError('Invalid block')
    for j in (2,3):
        np.testing.assert_array_equal(data[1,0,:,:7],data[j,0,:,:7])
    return (a,b),data


def publish(out,groups):
    out.mkdir(parents=True,exist_ok=True)
    def write(name,header,rows):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)

    write('census.csv',['a','b','arm','tick','island',*FIELDS],
          ([a,b,k,(h+1)*LIFE,i,*row] for (a,b),x in groups.items()
           for j,k in enumerate(ARMS) for h,block in enumerate(x[j])
           for i,row in enumerate(block)))
    write('communities.csv',['a','b','arm',*FIELDS],
          ([a,b,k,*x[j,-1].mean(0)] for (a,b),x in groups.items()
           for j,k in enumerate(ARMS)))
    estimates,table = [],[]
    for same in (False,True):
        panel = 'mixed' if not same else 'single'
        mean = np.mean([x[:,-1] for (a,b),x in groups.items() if (a==b)==same],axis=0)
        for arm in (0,2,3):
            for j,field in enumerate(FIELDS):
                x,y = mean[1,:,j],mean[arm,:,j]
                d = x-y
                h = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
                m = d.mean()
                estimates.append([panel,ARMS[arm],field,x.mean(),y.mean(),m,m-h,m+h])
                if field in ('occupancy','persist'):
                    table.append(f'| {panel} | {ARMS[arm]} | {field} | {x.mean():.3f} | {y.mean():.3f} | {m:+.3f} [{m-h:+.3f}, {m+h:+.3f}] |')
    write('contrasts.csv','panel comparator metric keep alternative delta lower upper'.split(),estimates)
    lo,hi = estimates[0][-2:]
    verdict = ('Storage supported more residents after founder turnover.' if lo>0 else
               'Storage supported fewer residents after founder turnover.' if hi<0 else
               'The population effect of storage remains unresolved.')
    (out/'Granary.md').write_bytes(Path('Granary.md').read_bytes())
    (out/'field-note-33.md').write_text(f"""# The Garden · Field Note 33

## The Granary

In [The Crossing](../G006/field-note-32.md), relocating residents left
the regional benefit uncertain. This time we left everyone at home and
changed what happened to excess food. Could a meal harvested today help
someone who had yet to be born?

{verdict}

| Founders | Compare with | Outcome | Keep | Alternative | Paired difference and 95% interval |
|---|---|---|---:|---:|---:|
{chr(10).join(table)}

The first row compares local storage with wasting surplus in mixed
communities. Occupancy averages living residents over decisions 513–2048.
Persist is the fraction inhabited at the end. Clear removes reserves once
at founder turnover. Scatter redistributes those reserves among sites.

Storage was automatic and invisible to the controllers. The experiment
tests the consequences of infrastructure. It cannot show that residents
chose to save, share or build anything.

[Protocol](Granary.md) · [Census](census.csv) ·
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study generations_study granary_study'
    names = [p+'.py' for p in files.split()]+['Granary.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,seeds=SEEDS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G007')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = [(a,b,weights,cache) for a,b in combinations_with_replacement(SEEDS,2)]
    with ProcessPoolExecutor(args.workers) as pool:
        groups = dict(pool.map(worker,jobs))
    publish(args.output,groups)
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
