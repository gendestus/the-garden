"""G011 · Before the Shortage"""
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
from inheritance_study import mutate
from island_policy import PARAMETERS
from island import stream
from generations_study import decisions, births, LIFE, HORIZON, PERIOD
from silence_study import SOURCE

SEEDS = tuple(range(3401,3409))
COUNT, SPLIT, TRAIN = 192, 11010, 11011
WIDTH, BINS = 4, 108
ARMS = ('forecast','random','local')
FIELDS = 'alive persist births deposits fees stored used imports exports balance occupancy'.split()


def features(w):
    distance = np.abs(w.sites[:,:,None,:]-w.pos[:,None,:,:]).sum(-1)
    live = w.energy>0
    near = np.where(live[:,None,:],distance,5).min(2).clip(max=5)
    low = np.where((live & (w.energy<=40))[:,None,:],distance,5).min(2).clip(max=5)
    return 36*w.kind+6*near+low


def rates(table):
    return (table[:,1]+1)/(table[:,0]+2)


def dispatch(stock,live,score,draw):
    """One shipment per eligible region. Randomize ties without changing ranks."""
    n,sites = stock.shape
    cargo = stock.reshape(-1,WIDTH*sites)
    regions = np.arange(len(cargo))
    eligible = np.where(live[:,None],stock,-1).reshape(cargo.shape)
    richest = eligible.max(1)
    source = np.where(eligible==richest[:,None],draw[0].reshape(cargo.shape),-1).argmax(1)
    other = (np.arange(WIDTH*sites)//sites)!=source[:,None]//sites
    priority = np.where(other & (eligible==0),score.reshape(cargo.shape),-1)
    best = priority.max(1)
    target = np.where(priority==best[:,None],draw[1].reshape(cargo.shape),-1).argmax(1)
    ok = (richest>=48) & (best>=0)
    r = regions[ok]
    cargo[r,source[ok]] -= 24
    cargo[r,target[ok]] += 24
    def totals(indices):
        return 24*np.bincount(r*WIDTH+indices[ok]//sites,minlength=n)
    return totals(source),totals(target)


def run(seed,weights,mode,table=None):
    fitting = mode=='fit'
    split = TRAIN if fitting else SPLIT
    w = Orchard(COUNT,11000,split,0)
    rng,ration,choice,mutation,route = [stream(11000,split,0,k) for k in range(88,93)]
    if fitting:
        table = np.zeros((BINS,2),dtype=int)
        missed = np.zeros_like(w.ready,dtype=bool)
    else:
        model = rates(table)
    occupancy = np.zeros(COUNT)
    traits = np.full((COUNT,N,2),2,dtype=int)
    memory = np.zeros((COUNT,N,13))
    age = np.zeros_like(w.energy)
    depth = np.zeros_like(age)
    stock = np.zeros_like(w.ready)
    born,deposits,stored,used,exports,imports = np.zeros((6,COUNT))
    history = []
    for tick in range(1,HORIZON+1):
        if w.energy.any():
            act,marks,memory = decisions(w,memory,weights[seed],None,None)
            old = w.energy.copy()
            age += old>0
            w.step(act,marks,'free')
            if fitting:
                site = w.zone[w.rows,w.flat(w.pos)]
                hungry = (w.energy>0) & (w.energy<=24) & (age<LIFE)
                i,j = np.where(hungry & (site>=0) & (stock[w.rows,site]==0))
                missed[i,site[i,j]] = True
            c = choice.random(old.shape)<traits[:,:,0]/4
            count,added,paid,_ = account(w,stock,old,ration.random(old.shape),c,2,age>=LIFE)
            deposits += count
            stored += added
            used += paid
            if tick%PERIOD==0:
                vacant = w.energy==0
                born += births(w,memory,age,traits,depth,rng)
                mutate(traits,vacant & (w.energy>0),mutation.random((COUNT,2)))
                live = (w.energy>0).any(1)
                if fitting:
                    if tick>PERIOD:
                        table[:,0] += np.bincount(keys[mask],minlength=BINS)
                        table[:,1] += np.bincount(keys[mask & missed],minlength=BINS)
                    keys = features(w)
                    mask = live[:,None] & (stock==0)
                    missed.fill(False)
                elif mode!='local' and tick<HORIZON:
                    score = model[features(w)] if mode=='forecast' else np.zeros_like(stock)
                    sent,received = dispatch(stock,live,score,route.random((2,*stock.shape)))
                    exports += sent
                    imports += received
        if tick>LIFE:
            occupancy += (w.energy>0).sum(1)
        if tick%LIFE==0:
            np.testing.assert_array_equal(stored+imports-used-exports,stock.sum(1))
            np.testing.assert_array_equal(exports.reshape(-1,WIDTH).sum(1),
                                          imports.reshape(-1,WIDTH).sum(1))
            size = (w.energy>0).sum(1)
            history.append(np.column_stack((size,size>0,born,deposits,deposits*2,
                           stored,used,imports,exports,stock.sum(1),occupancy/max(1,tick-LIFE))))
    return table if fitting else np.array(history)


def worker(job):
    seed,weights,cache = job
    dest = cache/f'{seed}.npz'
    if not dest.exists():
        print('G011',seed,flush=True)
        table = run(seed,weights,'fit')
        data = np.array([run(seed,weights,arm,table) for arm in ARMS])
        temp = dest.with_suffix('.tmp')
        with temp.open('wb') as f:
            np.savez(f,data=data,table=table)
        temp.replace(dest)
    with np.load(dest,allow_pickle=False) as block:
        data,table = block['data'],block['table']
    if data.shape!=(len(ARMS),HORIZON//LIFE,COUNT,len(FIELDS)) or not np.isfinite(data).all():
        raise ValueError('Invalid block')
    if table.shape!=(BINS,2) or not (table[:,0]>=table[:,1]).all() or table.min()<0:
        raise ValueError('Invalid model')
    return seed,(data,table)


def publish(out,groups):
    out.mkdir(parents=True,exist_ok=True)
    def write(name,header,rows):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)
    write('models.csv','seed kind nearest low opportunities shortages probability'.split(),
          ([seed,i//36,i//6%6,i%6,*row,p] for seed,(_,table) in groups.items()
           for i,(row,p) in enumerate(zip(table,rates(table)))))
    groups = {s:x for s,(x,_) in groups.items()}
    write('census.csv',['seed','mode','tick','region','island',*FIELDS],
          ([seed,arm,(h+1)*LIFE,i//WIDTH,i%WIDTH,*row] for seed,x in groups.items()
           for j,arm in enumerate(ARMS) for h,block in enumerate(x[j])
           for i,row in enumerate(block)))
    # Sum within a ring before averaging over the fixed controller panel.
    rings = np.stack(list(groups.values()))[:,:,-1].reshape(
        len(groups),len(ARMS),-1,WIDTH,len(FIELDS)).sum(3)
    write('regions.csv',['seed','mode','region',*FIELDS],
          ([seed,arm,i,*row] for seed,x in zip(groups,rings)
           for arm,block in zip(ARMS,x) for i,row in enumerate(block)))
    means = rings.mean(0)
    d = means[0,:,-1]-means[1,:,-1]
    m = d.mean()
    h = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
    write('contrast.csv','forecast random local difference lower upper'.split(),
          [[*means[:,:,-1].mean(1),m,m-h,m+h]])
    verdict = ('Forecast regions sustained more residents.' if m-h>0 else
               'Random delivery sustained more residents.' if m+h<0 else
               'The interval leaves the direction unresolved.')
    rows = [f'| {arm} | {v[-1]:.2f} | {v[1]:.2f} | {v[7]/24:.1f} |'
            for arm,v in zip(ARMS,means.mean(1))]
    (out/'Forecast.md').write_bytes(Path('Forecast.md').read_bytes())
    (out/'field-note-37.md').write_text(f"""# The Garden · Field Note 37

## Before the Shortage

[The Last Harvest](../G010/field-note-36.md) waited for a settlement to
empty. This time we trained a dispatcher to predict where the next
hungry visitor would find an empty store. We froze its estimates before
using them on fresh maps.

Compared with random delivery, the estimated change was **{m:+.3f}
residents per four islands** (95% interval {m-h:+.3f} to {m+h:+.3f}).
{verdict}

| Delivery | Mean residents after founder turnover | Islands inhabited at end | Shipments |
|---|---:|---:|---:|
{chr(10).join(rows)}

All means include empty regions. The interval uses {len(d)} paired
region scores averaged over the eight controllers. Local storage gives
a descriptive baseline. Routes change future supplies, so an identical
dispatch rule for shipment size and timing can yield different volumes.

The dispatcher has global observations and free transport. The inhabitants
themselves did not learn to trade.

[Protocol](Forecast.md) · [Models](models.csv) · [Census](census.csv) ·
[Regions](regions.csv) · [Estimate](contrast.csv)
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study generations_study granary_study contributors_study inheritance_study forecast_study'
    names = [p+'.py' for p in files.split()]+['Forecast.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,train=TRAIN,split=SPLIT,seeds=SEEDS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G011')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = [(s,weights,cache) for s in SEEDS]
    with ProcessPoolExecutor(args.workers) as pool:
        groups = dict(pool.map(worker,jobs))
    publish(args.output,groups)
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
