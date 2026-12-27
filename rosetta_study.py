"""Evaluate the final 3405 and 3403 joint controllers without training."""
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

from island_policy import PARAMETERS
from rosetta import ACTIONS, POPS, WORDS, contexts, dictionary, probes, simulate
from silence_study import SOURCE

COUNT, SPLIT, HORIZON, SHAMS = 64, 111, 512, 8
OUTCOMES = ['survival','joint63','meals','emitted','foreign','changed']


def worker(job):
    key, cache, weights, mappings = job
    seed,mode,a,b = key
    path = cache/('-'.join(map(str,key))+'.npy')
    if not path.exists():
        print('G003-D',*key,flush=True)
        x = weights[seed]
        if mode=='swap':
            tape = np.load(cache/f'{seed}-track.npy',allow_pickle=False)
            result = simulate(seed,SPLIT,x,COUNT,tape=tape,replace=(a,b),ticks=HORIZON)[0]
        else:
            other = weights[b]
            mapping = mappings.get(mode)
            if mapping is not None and seed==POPS[1]:
                mapping = np.argsort(mapping)
            result = simulate(3501,SPLIT+2,x,COUNT,other,mapping,mode=='silent',ticks=HORIZON)[0]
        temp = path.with_suffix('.tmp.npy')
        np.save(temp,result)
        temp.replace(path)
    data = np.load(path,allow_pickle=False)
    if data.shape!=(COUNT,len(OUTCOMES)) or not np.isfinite(data).all():
        raise ValueError(key)
    return data


def interval(delta):
    width = t.ppf(.975,len(delta)-1)*np.std(delta,ddof=1)/np.sqrt(len(delta))
    return [delta.mean(),delta.mean()-width,delta.mean()+width]


def report(out, matrices, contrasts, listening, mapping):
    lines = []
    for seed in POPS:
        lines.extend([f'### Population {seed}', '',
                      '| Original / replacement | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |',
                      '|---|---:|---:|---:|---:|---:|---:|---:|---:|'])
        for a in range(1,9):
            lines.append(f'| {a} | '+' | '.join(f'{matrices[seed,a,b]:+.1f}' for b in range(1,9))+' |')
        lines.append('')
    tests = '\n'.join(f'| {label} | {mu:+.2f} | {lo:+.2f} to {hi:+.2f} |'
                      for label,mu,lo,hi in contrasts)
    def eat(word):
        return np.mean([r[11] for r in listening if r[0]==3405 and r[5]==word])
    note = f"""# The Garden · Field Note 18

## The Rosetta Stone

In the [previous study](../G003-C/field-note-17.md), population 3405 used
mark 7 for most of its speech. What would a listener do if the very same
moment brought a different mark?

At the sampled decisions in 3405, the mean probability of attempting
harvest was {eat(7):.1%} with 7, {eat(6):.1%} with 6, {eat(3):.1%} with 3
and {eat(0):.1%} with silence. Each comparison holds the listener's
surroundings, energy and memory fixed. [Watch the replay](replay.html)
by downloading the HTML and opening it locally.

### What does one substitution cost?

Each entry is the average survival lost in ticks per inhabitant when the
row mark becomes the column mark. Positive values mean the change hurt.
We fixed the original emission schedule for surviving speakers. New life
beyond that schedule adds silence. The replay therefore tests a fixed
conversation and can diverge from a live exchange.

{chr(10).join(lines)}
### Can a behavioral dictionary help?

The translation of marks 1 through 8 from 3405 to 3403 was
**{', '.join(map(str,mapping[1:]))}**. We matched immediate changes
in action probabilities before testing on fresh islands.

| Survival comparison | Ticks | Paired 95% interval |
|---|---:|---:|
{tests}

A translation claim needs a gain over raw contact and arbitrary dictionaries.
Even a gain would leave open whether the inhabitants share meanings.
Intervals describe island variation for two selected populations, with no
correction for multiple comparisons. See the [protocol](../../Rosetta.md),
[listener branches](listeners.csv) and [sender probes](senders.csv).
"""
    (out/'field-note-18.md').write_text(note,encoding='utf8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    raw = Path('artifacts/G003-B/policies.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE:
        raise ValueError('Expected published G003-B policies')
    policies = json.loads(raw)
    weights = {s:np.array(policies[f'{s}-joint']['2048']) for s in POPS}
    if any(x.shape!=(PARAMETERS,) or not np.isfinite(x).all() for x in weights.values()):
        raise ValueError('Invalid controller')
    files = 'island.py island_policy.py commons.py silence.py silence_study.py rosetta.py rosetta_study.py rosetta.html'.split()
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,horizon=HORIZON,shams=SHAMS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={s:hashlib.sha256(Path(s).read_bytes()).hexdigest() for s in files}),
                      sort_keys=True,indent=2)
    cache = Path('runs/G003-D')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    left,right = POPS
    mapping,cost = dictionary(weights[left],weights[right])
    mappings = {'translated':mapping}
    gen = np.random.default_rng(3501)
    for i in range(SHAMS):
        mappings[f'arbitrary{i}'] = np.r_[0,gen.permutation(np.arange(1,9))]
    jobs, replay, natural, listening, senders = [],{},{},[],[]
    for s,x in weights.items():
        natural[s],tape,replay[s] = simulate(s,SPLIT,x,COUNT,record=True,ticks=HORIZON)
        np.save(cache/f'{s}-track.npy',tape)
        listening.extend(probes(s,x,COUNT,SPLIT+1))
        grid,prob = contexts(x)
        senders.extend([s,*g,*p] for g,p in zip(grid,prob))
        jobs.extend((s,'swap',a,b) for a in range(1,9) for b in range(1,9))
        jobs.append((s,'home',0,s))
        jobs.extend((s,mode,0,right if s==left else left) for mode in ('raw','silent',*mappings))
    swaps, contacts, estimates, matrices, mixed = [],[],[],{},{}
    with ProcessPoolExecutor(args.workers) as pool:
        tasks = [(k,cache,weights,mappings) for k in jobs]
        for (s,mode,a,b),data in zip(jobs,pool.map(worker,tasks)):
            if mode=='swap':
                if a==b:
                    np.testing.assert_array_equal(data,natural[s])
                diff = natural[s][:,0]-data[:,0]
                matrices[s,a,b] = diff.mean()
                estimates.append([s,a,b,*interval(diff),int(data[:,5].sum())])
                swaps.extend([s,a,b,j,*row] for j,row in enumerate(data))
            else:
                contacts.extend([s,b,mode,j,*row] for j,row in enumerate(data))
                mixed[s,mode] = data[:,0]
    def average(mode):
        return (mixed[left,mode]+mixed[right,mode])/2
    arbitrary = np.mean([average(f'arbitrary{i}') for i in range(SHAMS)],axis=0)
    contrasts = [[f'translated minus {m}',*interval(average('translated')-average(m))]
                 for m in ('raw','silent','home')]
    contrasts.append(['translated minus arbitrary mean',*interval(average('translated')-arbitrary)])
    contrasts.append(['raw minus home',*interval(average('raw')-average('home'))])
    out = args.output
    out.mkdir(parents=True)
    (out/'manifest.json').write_text(meta)
    (out/'dictionary.json').write_text(json.dumps(dict(cost=cost.tolist(),
        maps={k:v.tolist() for k,v in mappings.items()}),indent=2))
    html = Path('rosetta.html').read_text(encoding='utf8')
    (out/'replay.html').write_text(html.replace('__DATA__',json.dumps(replay,separators=(',',':'))),encoding='utf8')
    ci = ['mean','low','high']
    for name,header,data in [
        ('listeners',['seed','island','slot','joint_in_reach','original','forced',*ACTIONS,*WORDS,
                      'first_action','stationary32','waiting32','speaking32','meals32'],listening),
        ('senders',['seed','previous_food','food','neighbor','high_energy','heard',*ACTIONS,*WORDS],senders),
        ('swaps',['seed','from','to','island',*OUTCOMES],swaps),
        ('matrix',['seed','from','to',*ci,'replacements'],estimates),
        ('contact',['first','second','mode','island',*OUTCOMES],contacts),
        ('translation',['comparison',*ci],contrasts)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(data)
    report(out,matrices,contrasts,listening,mapping)


if __name__=='__main__':
    main()
