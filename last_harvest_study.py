"""G010 · The Last Harvest"""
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
COUNT, SPLIT = 192, 10010
WIDTH = 4
ARMS = ('local','relay')
FIELDS = 'alive persist births deposits fees stored used imports exports balance'.split()


def relay(stock, occupied):
    """Send abandoned balances clockwise within each ring, preserving site indices."""
    sent = np.zeros(len(stock),dtype=int)
    received = np.zeros_like(sent)
    source = np.flatnonzero(~occupied & stock.any(1))
    if len(source):
        ring = source[:,None]//WIDTH*WIDTH
        options = ring+(source[:,None]+np.arange(1,WIDTH))%WIDTH
        live = occupied[options]
        target = options[np.arange(len(source)),live.argmax(1)]
        valid = live.any(1)
        source,target = source[valid],target[valid]
        sent[source] = stock[source].sum(1)
        np.add.at(received,target,sent[source])
        np.add.at(stock,target,stock[source])
        stock[source] = 0
    return sent,received


def run(seed,weights,mode):
    cost = 2
    w = Orchard(COUNT,10000,SPLIT,0)
    rng,ration,choice,mutation = [stream(10000,SPLIT,0,k) for k in (88,89,90,91)]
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
            c = choice.random(old.shape)<traits[:,:,0]/4
            count,added,paid,_ = account(w,stock,old,ration.random(old.shape),c,cost,age>=LIFE)
            deposits += count
            stored += added
            used += paid
            if tick%PERIOD==0:
                vacant = w.energy==0
                born += births(w,memory,age,traits,depth,rng)
                mutate(traits,vacant & (w.energy>0),mutation.random((COUNT,2)))
                if mode=='relay':
                    sent,received = relay(stock,(w.energy>0).any(1))
                    exports += sent
                    imports += received
        if tick%LIFE==0:
            np.testing.assert_array_equal(stored+imports-used-exports,stock.sum(1))
            np.testing.assert_array_equal(exports.reshape(-1,WIDTH).sum(1),
                                          imports.reshape(-1,WIDTH).sum(1))
            size = (w.energy>0).sum(1)
            history.append(np.column_stack((size,size>0,born,deposits,
                                            deposits*cost,stored,used,imports,exports,stock.sum(1))))
    return np.array(history)


def worker(job):
    seed,weights,cache = job
    dest = cache/f'{seed}.npy'
    if not dest.exists():
        print('G010',seed,flush=True)
        data = np.array([run(seed,weights,arm) for arm in ARMS])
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

    write('census.csv',['seed','mode','tick','region','island',*FIELDS],
          ([seed,arm,(h+1)*LIFE,i//WIDTH,i%WIDTH,*row] for seed,x in groups.items()
           for j,arm in enumerate(ARMS) for h,block in enumerate(x[j])
           for i,row in enumerate(block)))
    # Sum within a ring before averaging over the fixed controller panel.
    rings = np.stack(list(groups.values()))[:,:,-1].reshape(
        len(groups),2,-1,WIDTH,len(FIELDS)).sum(3)
    write('regions.csv',['seed','mode','region',*FIELDS],
          ([seed,arm,i,*row] for seed,x in zip(groups,rings)
           for arm,block in zip(ARMS,x) for i,row in enumerate(block)))
    base,linked = rings.mean(0)
    d = linked[:,1]-base[:,1]
    m = d.mean()
    h = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
    write('contrast.csv','local relay difference lower upper'.split(),
          [[base[:,1].mean(),linked[:,1].mean(),m,m-h,m+h]])
    verdict = ('More islands remained inhabited with transfers.' if m-h>0 else
               'Fewer islands remained inhabited with transfers.' if m+h<0 else
               'The interval leaves the direction unresolved.')
    diff = rings[:,1,:,1]-rings[:,0,:,1]
    rows = [f'| {arm} | {v[1]:.3f} | {v[0]:.2f} | {v[7]:.1f} | {v[6]:.1f} |'
            for arm,v in zip(ARMS,rings.mean((0,2)))]
    (out/'LastHarvest.md').write_bytes(Path('LastHarvest.md').read_bytes())
    (out/'field-note-36.md').write_text(f"""# The Garden · Field Note 36

## The Last Harvest

[In G009](../G009/field-note-35.md), the last resident could die beside a
full store. At the primary fee, empty islands held 114,667 units at the
final census. We gave each island three neighbors and let its reserves
travel after its last resident died.

At decision 2,048 the change was **{m:+.3f} inhabited islands per four**
(95% interval {m-h:+.3f} to {m+h:+.3f}). {verdict}

| Rule | Inhabited | Residents | Transferred | Consumed from stores |
|---|---:|---:|---:|---:|
{chr(10).join(rows)}

These are means per starting region. Among {diff.size} paired histories,
{(diff>0).sum()} ended with more inhabited islands, {(diff<0).sum()} with
fewer and {(diff==0).sum()} with the same count. The interval uses
{len(d)} independent region draws after averaging over controllers.

Cargo can move more than once. Consumption includes local food. We cannot
tell how much imported food was eaten. The simulator arranged transport
for free. No resident had to discover a route or agree to share.

[Protocol](LastHarvest.md) · [Census](census.csv) ·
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study generations_study granary_study contributors_study inheritance_study last_harvest_study'
    names = [p+'.py' for p in files.split()]+['LastHarvest.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,seeds=SEEDS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G010')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = [(s,weights,cache) for s in SEEDS]
    with ProcessPoolExecutor(args.workers) as pool:
        groups = dict(pool.map(worker,jobs))
    publish(args.output,groups)
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
