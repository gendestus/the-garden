"""A008. Repeated selection and paired neutral transmission on the A007 task."""
import argparse
import csv
import hashlib
import json
import os
import platform
import random
import statistics as stats
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from first_populations import alive
from transplant import plant

VERBS = ('wait','take','drop','eat','move','give','bud')
SIZE, REPS, HORIZON = 24, 16, 256
CHECKS = (0,8,32,64,128)
SIGMA = .1


def score(seed, genome):
    """Same lineage_ticks as A007. With no living relatives recovery is impossible."""
    colony = plant(seed, genome)
    w = colony.eco.world
    line = {'p1'}
    total = 0
    while w.tick < HORIZON:
        count = len(line.intersection(alive(colony).values()))
        if not count:
            break
        total += count
        colony.step()
        for i in w.history[-1]['births']:
            if w.people[i]['parents'][0] in line:
                line.add(i)
    return total


def initialize(rep):
    rng = random.Random(3000000+rep)
    pop = [{v:[rng.uniform(-1,1) for _ in range(8)] for v in VERBS} for _ in range(SIZE)]
    return dict(step=0,selected=pop,neutral=pop,curve=[],training=[])


def advance(state,rep):
    step = state['step']
    seeds = [1000000+300*rep+2*step+i for i in range(2)]
    values = [sum(score(s,g) for s in seeds) for g in state['selected']]
    rng = random.Random(4000000+300*rep+step)
    parents = rng.choices(range(SIZE),weights=values,k=SIZE)
    permutation = list(range(SIZE))
    rng.shuffle(permutation)
    selected,neutral = [],[]
    for i in parents:
        # Same number of children per family and identical mutation noise per slot.
        delta = {v:[rng.gauss(0,SIGMA) for _ in range(8)] for v in VERBS}
        for target,parent in ((selected,state['selected'][i]),
                              (neutral,state['neutral'][permutation[i]])):
            target.append({v:[x+y for x,y in zip(parent[v],delta[v])] for v in VERBS})
    state['selected'],state['neutral'] = selected,neutral
    state['training'].append([rep,step,stats.mean(values)/2,len(set(parents))])
    state['step'] += 1


def evaluate(state,rep):
    # Fixed positions, independent of fitness. Evaluation never changes training RNGs.
    for i in range(0,SIZE,3):
        for j in range(8):
            seed = 2000000+10*rep+j
            a = score(seed,state['selected'][i])
            b = score(seed,state['neutral'][i])
            state['curve'].append([rep,state['step'],i,seed,a,b])


def worker(job):
    rep,cache = job
    path = cache/f'{rep}.json'
    if path.exists():
        state = json.loads(path.read_text())
    else:
        state = initialize(rep)
        evaluate(state,rep)
    while state['step']<CHECKS[-1]:
        advance(state,rep)
        if state['step'] in CHECKS:
            evaluate(state,rep)
            print('replicate',rep,'generation',state['step'],flush=True)
        if state['step']%4==0 or state['step'] in CHECKS:
            temp = path.with_suffix(f'.{os.getpid()}.tmp')
            temp.write_text(json.dumps(state,allow_nan=False))
            temp.replace(path)
    return state


def summarize(curve):
    from scipy.stats import t
    results = []
    for step in CHECKS:
        pairs = []
        for rep in range(REPS):
            rows = [r for r in curve if r[:2]==[rep,step]]
            keys = {(r[2],r[3]) for r in rows}
            expected = {(i,2000000+10*rep+j) for i in range(0,SIZE,3) for j in range(8)}
            if keys!=expected or len(keys)!=len(rows):
                raise ValueError('Incomplete evaluation block')
            if step==0 and any(r[4]!=r[5] for r in rows):
                raise ValueError('Unequal starting populations')
            pairs.append(tuple(stats.mean(r[k] for r in rows) for k in (4,5)))
        diffs = [a-b for a,b in pairs]
        m = stats.mean(diffs)
        h = float(t.ppf(.975,REPS-1))*stats.stdev(diffs)/REPS**.5
        results.append([step,stats.mean(a for a,b in pairs),stats.mean(b for a,b in pairs),
                        m,m-h,m+h,sum(d>0 for d in diffs)])
    return results


def publish(states,out,meta):
    curve = [row for s in states for row in s['curve']]
    summary = summarize(curve)
    out.mkdir(parents=True,exist_ok=False)
    def write(file,header,rows):
        with (out/file).open('w',newline='') as f:
            w = csv.writer(f,lineterminator='\n')
            w.writerow(header.split())
            w.writerows(rows)
    write('evaluation.csv','replicate generation slot seed selected neutral',curve)
    write('training.csv','replicate generation mean_score distinct_parents',
          [r for s in states for r in s['training']])
    write('curve.csv','generation selected neutral difference lower upper wins',summary)
    (out/'manifest.json').write_text(meta+'\n')
    # Archive all final weights for later transplantation without rerunning training.
    final = [{k:s[k] for k in ('selected','neutral')} for s in states]
    (out/'populations.json').write_text(json.dumps(final,separators=(',',':'))+'\n')
    step,a,b,m,lo,hi,wins = summary[-1]
    verdict = ('The interval supports a training advantage.' if lo>0 else
               'The interval favors neutral transmission.' if hi<0 else
               'The direction remains unresolved.')
    rows = '\n'.join(f'| {g} | {x:.2f} | {y:.2f} | {d:+.2f} | {n} |'
                     for g,x,y,d,_,_,n in summary)
    (out/'field-note-40.md').write_text(f"""# The Garden · Field Note 40

## What changed with practice?

At generation {step}, selected lines averaged {a:.2f} lineage-ticks on
unseen maps and neutral lines averaged {b:.2f}. The paired difference was
{m:+.2f} (95% interval {lo:+.2f} to {hi:+.2f}). {verdict}

| Generation | Selected | Neutral | Difference | Positive replicates of {REPS} |
|---|---:|---:|---:|---:|
{rows}

Only the last row tests the prediction. Compare the selected column to
generation zero as well. A lead over declining controls need not mean
absolute improvement. We explicitly selected for family occupancy.
These observations alone cannot establish cooperation or a social norm.

[Design](../../Evolution.md) · [Evaluation](evaluation.csv) · [Training](training.csv)
""")


def main():
    import scipy
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    files = 'agency.py world.py ecology.py colony.py first_populations.py transplant.py evolution.py Evolution.md'
    meta = json.dumps(dict(python=platform.python_version(),scipy=scipy.__version__,
        size=SIZE,replicates=REPS,horizon=HORIZON,checks=CHECKS,sigma=SIGMA,
        code={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files.split()}),
        sort_keys=True,indent=2)
    cache = Path('runs/A008')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    with ProcessPoolExecutor(args.workers) as pool:
        states = list(pool.map(worker,[(r,cache) for r in range(REPS)]))
    publish(states,args.output,meta)


if __name__=='__main__':
    main()
