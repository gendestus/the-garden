"""G004 · The Lean Season. Whole communities under a temporary food shock."""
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
from silence import choose
from silence_study import SOURCE

SEEDS = tuple(range(3401,3409))
COUNT, SPLIT = 64, 401
START, END = 64, 160
ARMS = ('free','free_cut','free_shuffle')
CHECKS = (64,96,128,160,192,256,384,512)
FIELDS = ['life','meals','joint','extinct',*[f'alive_{i}' for i in CHECKS]]


def season(w):
    # All solo sites would be ready by END even if harvested just before START.
    w.ready[w.kind==0] = END


def channel(step,arm):
    # A step's outgoing mark is read one decision later.
    return arm if START<=step+1<END else 'free'


def run(a,b,weights,shock,arm):
    w = Commons(COUNT,a,SPLIT,b)
    memory = np.zeros((COUNT,N,13))
    snapshots = []
    for step in range(TICKS):
        if step==START:
            before = w.lifetime.sum(1)
            meals = w.stats['meals'].copy()
            joint = w.stats['tree']+w.stats['large']
            if shock:
                season(w)
        if w.energy.any():
            actions,marks,memory = choose(w,memory,weights[a],weights[b] if a!=b else None)
            w.step(actions,marks,channel(step,arm))
        if step+1 in CHECKS:
            snapshots.append((w.energy>0).sum(1))
    return np.column_stack(((w.lifetime.sum(1)-before)/N,w.stats['meals']-meals,
                            w.stats['tree']+w.stats['large']-joint,snapshots[-1]==0,*snapshots))


def worker(job):
    a,b,weights,cache = job
    dest = cache/f'{a}-{b}.npy'
    if not dest.exists():
        print('G004',a,b,flush=True)
        data = np.array([[run(a,b,weights,d,k) for k in ARMS] for d in (False,True)])
        temp = dest.with_suffix('.tmp')
        with temp.open('wb') as f:
            np.save(f,data)
        temp.replace(dest)
    data = np.load(dest,allow_pickle=False)
    if data.shape!=(2,3,COUNT,len(FIELDS)) or not np.isfinite(data).all():
        raise ValueError('Invalid block')
    if not np.all(data[:,:,:,4]==data[0,0,:,4]):
        raise ValueError('Pre-shock survivor mismatch')
    return (a,b),data


def effects(data):
    # Population means, environment by channel by endpoint.
    normal,lean = data.mean(axis=2)
    return np.array([normal[0]-normal[1],lean[0]-lean[1],
                     (lean[0]-lean[1])-(normal[0]-normal[1]),lean[0]-lean[2]])


def publish(out,groups):
    out.mkdir(parents=True,exist_ok=True)
    def write(name,header,rows):
        with (out/name).open('w',newline='',encoding='utf8') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)

    write('islands.csv',['a','b','island','lean','channel',*FIELDS],
          ([a,b,i,d,k,*data[d,j,i]] for (a,b),data in groups.items()
           for d in range(2) for j,k in enumerate(ARMS) for i in range(COUNT)))
    names = ['normal_voice','lean_voice','buffer','lean_vs_shuffle']
    contrasts = {key:effects(v) for key,v in groups.items()}
    write('communities.csv',['a','b','contrast',*FIELDS],
          ([a,b,name,*values[j]] for (a,b),values in contrasts.items()
           for j,name in enumerate(names)))
    pure = np.stack([contrasts[s,s] for s in SEEDS])
    mixed = np.stack([v for (a,b),v in contrasts.items() if a!=b])
    avg = pure.mean(0)
    half = t.ppf(.975,len(SEEDS)-1)*pure.std(0,ddof=1)/np.sqrt(len(SEEDS))
    write('summary.csv',['contrast','metric','single_mean','lower','upper','mixed_mean'],
          ([name,k,avg[j,i],avg[j,i]-half[j,i],avg[j,i]+half[j,i],mixed[:,j,i].mean()]
           for j,name in enumerate(names) for i,k in enumerate(FIELDS)))
    table = []
    for s in SEEDS:
        x = contrasts[s,s][:,0]
        table.append(f'| {s} | {x[0]:+.2f} | {x[1]:+.2f} | {x[2]:+.2f} |')
    m,h = avg[2,0],half[2,0]
    verdict = ('The interval supports the predicted increase.' if m-h>0 else
               'The interval favors a smaller benefit during scarcity.' if m+h<0 else
               'The interval leaves the direction unresolved.')
    (out/'Season.md').write_bytes(Path('Season.md').read_bytes())
    (out/'field-note-30.md').write_text(f"""# The Garden · Field Note 30

## The Lean Season

What happens when every food source an inhabitant can harvest alone
disappears for 96 ticks? We replayed the same islands with and without
that shock. In half of this comparison the inhabitants could hear one
another. In the other half we interrupted delivery during the same window.

Across eight independently trained populations, the value of communication
changed by **{m:+.2f} living ticks per original inhabitant** during the
food shock (95% interval {m-h:+.2f} to {m+h:+.2f}). {verdict}

| Population | Voice benefit in normal conditions | Voice benefit under shock | Change |
|---|---:|---:|---:|
{chr(10).join(table)}

Each benefit is the difference in remaining lifetime with messages
delivered versus blocked, including the recovery period. A positive
change can occur even when both benefits are negative.

### When two populations share an island

Across all 28 pairings, the average change was {mixed[:,2,0].mean():+.2f}
ticks. The pairings share founders, so this is descriptive. The agents
used their original policies without translation or further training.

[Protocol](Season.md) · [Survival and harvest results](summary.csv) ·
[Each community](communities.csv) · [Island records](islands.csv)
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
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study silence silence_study season_study'
    names = [p+'.py' for p in files.split()]+['Season.md']
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,seeds=SEEDS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in names}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G004')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = [(a,b,weights,cache) for a,b in combinations_with_replacement(SEEDS,2)]
    with ProcessPoolExecutor(args.workers) as pool:
        groups = dict(pool.map(worker,jobs))
    publish(args.output,groups)
    (args.output/'manifest.json').write_text(meta)


if __name__=='__main__':
    main()
