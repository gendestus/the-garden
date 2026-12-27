"""G003-C · The Meaning of Silence. Evaluation only."""
import argparse
import csv
import hashlib
import itertools
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import t

from apprenticeship_study import SEEDS, STEPS
from island_policy import PARAMETERS
from silence import ARMS, FIELDS, rollout

SOURCE = '23081b575da46d2fe71b8ff0fdf9399c516b6ea732cd3ba66be0bf8877fe4416'
CAL, COUNT = 16, 32
SPLIT = 91


def vocabulary(counts):
    n = sum(counts)
    if not n:
        return None, None, None
    p = np.asarray(counts,dtype=float)/n
    return int(p.argmax()+1), float(p.max()), float(-np.sum(p[p>0]*np.log2(p[p>0])))


def single(key, weights):
    seed, training, step = key
    x = np.asarray(weights)
    _, calibration, _ = rollout(seed,x,CAL,SPLIT, audit=True)
    counts = calibration.words['all']
    dominant, share, _ = vocabulary(counts[1:])
    if dominant is None:
        raise ValueError(f'No calibration speech for {key}')
    frequencies = counts/counts.sum()
    natural, profile, tape = rollout(seed,x,COUNT,SPLIT+1,audit=True)
    replay = rollout(seed,x,COUNT,SPLIT+1,'replay',tape=tape)[0]
    np.testing.assert_array_equal(natural,replay)
    records = []
    for arm in ARMS:
        data = natural if arm=='natural' else rollout(
            seed,x,COUNT,SPLIT+1,arm,dominant,frequencies,tape)[0]
        records.extend([*key,arm,j,*row] for j,row in enumerate(data.tolist()))
    words = []
    for event, hist in [('calibration',counts), *profile.words.items()]:
        n = int(hist.sum())
        words.append([*key,event,n,1-float(hist[0])/n if n else None,
                      *vocabulary(hist[1:]),*hist.tolist()])
    responses = [[*key,i,*row] for i,row in enumerate(profile.responses.tolist())]
    return records, words, responses, share


def worker(job):
    key, weights, cache = job
    path = cache/('-'.join(map(str,key))+'.json')
    if path.exists():
        return json.loads(path.read_text())
    print('G003-C', *key, flush=True)
    if len(key)==3:
        result = single(key,weights)
    else:
        result = []
        x,y = map(np.asarray,weights)
        for arm in ('natural','silent'):
            data = rollout(3500,x,COUNT,SPLIT+2,arm,guest=y)[0]
            result.extend([*key,arm,j,*row] for j,row in enumerate(data.tolist()))
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(result,allow_nan=False))
    tmp.replace(path)
    return result


def summarize(records, shares):
    groups = {}
    for seed,training,step,arm,j,*values in records:
        group = groups.setdefault((seed,training,step,arm),{})
        if j in group:
            raise ValueError('Duplicate island')
        group[j] = values
    means = {}
    for key,group in groups.items():
        if set(group) != set(range(COUNT)):
            raise ValueError(key)
        means[key] = np.mean(list(group.values()),axis=0)
    seeds, pooled = [], {}
    pairs = [('natural',a) for a in ARMS[1:]] + [('collapse','silent'),('collapse','continuous')]
    for key,share in shares.items():
        seed,training,step = key
        for a,b in pairs:
            diff = means[key+(a,)]-means[key+(b,)]
            for metric,value in zip(FIELDS[:2],diff[:2]):
                seeds.append([*key,a,b,metric,value])
                for group in (['all','dominant95'] if share >= .95 else ['all']):
                    pooled.setdefault((training,step,group,a,b,metric),[]).append(value)
    estimates = []
    for key,values in pooled.items():
        n = len(values)
        mu = np.mean(values)
        width = t.ppf(.975,n-1)*np.std(values,ddof=1)/np.sqrt(n) if n>1 else None
        estimates.append([*key,n,mu,mu-width if width else None,mu+width if width else None])
    return seeds, estimates


def contacts(records):
    survival = {(a,b,arm,j):life for a,b,arm,j,life,*_ in records}
    rows = []
    for a,b in itertools.combinations(SEEDS,2):
        gaps = []
        for arm in ('natural','silent'):
            def mean(i,k):
                return np.mean([survival[i,k,arm,j] for j in range(COUNT)])
            gaps.append((mean(a,b)+mean(b,a)-mean(a,a)-mean(b,b))/2)
        rows.append([a,b,*gaps,gaps[0]-gaps[1]])
    return rows


def chart(out, words):
    colors = ['#165d61','#b34c28','#4267ac','#d59e2a','#804192','#6e9238','#be6483','#5f6171']
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 590">',
           '<rect width="900" height="590" fill="#faf7ee"/>',
           '<g font-family="sans-serif" font-size="16" fill="#213831">',
           '<text x="26" y="38" font-size="24">Which symbols survived training?</text>',
           '<text x="26" y="69">Joint-trained populations · each bar shows the share of emitted marks, excluding silence.</text>']
    for i,color in enumerate(colors):
        x = 105+i*92
        svg.append(f'<rect x="{x}" y="92" width="21" height="18" fill="{color}"/>'
                   f'<text x="{x+28}" y="107">{i+1}</text>')
    for i,u in enumerate(STEPS):
        x = 110+750*i/len(STEPS)
        width = 750/len(STEPS)-8
        svg.append(f'<text x="{x+width/2}" y="154" text-anchor="middle">{u}</text>')
        for j,seed in enumerate(SEEDS):
            y = 174+j*45
            if not i:
                svg.append(f'<text x="28" y="{y+21}">{seed}</text>')
            counts = next(r[10:] for r in words if r[:4]==[seed,'joint',u,'all'])
            left = x
            for count,color in zip(counts,colors):
                w = width*count/max(1,sum(counts))
                svg.append(f'<rect x="{left}" y="{y}" width="{w}" height="30" fill="{color}"/>')
                left += w
    svg.append('<text x="26" y="562">Rows are seeds. Columns are training updates. Symbol numbers have no assigned meaning.</text>')
    (out/'vocabulary.svg').write_text('\n'.join(svg+['</g></svg>']))


def report(out, words, estimates, pairs):
    chart(out, words)

    def fmt(x):
        return 'NA' if x is None else f'{x:.3f}'

    table = []
    for step in STEPS:
        profiles = [r for r in words if r[1:4]==['joint',step,'all']]
        shares = [r[7] for r in profiles if r[7] is not None]
        entropy = [r[8] for r in profiles if r[8] is not None]
        def average(values):
            return fmt(np.mean(values)) if values else 'NA'
        table.append(f'| {step} | {average(shares)} | {average(entropy)} | '
                     f'{sum(v>=.95 for v in shares)} |')
    rows = []
    for training,u,group,a,b,metric,n,mu,lo,hi in estimates:
        if training=='joint' and u==STEPS[-1] and metric=='survival':
            rows.append(f'| {group} | {a} − {b} | {n} | {mu:+.2f} | {fmt(lo)} to {fmt(hi)} |')
    mixed, quiet, gap = np.mean([r[2:] for r in pairs],axis=0)
    note = f"""# The Garden · Field Note 17

## The Meaning of Silence

At the end of [The Long Apprenticeship](../G003-B/field-note-16.md),
shuffling symbols barely changed what some populations heard.
We counted what each population actually said on fresh islands.

![Symbol shares by population and update](vocabulary.svg)

| Update | Mean top share | Mean entropy in bits | Seeds at or above 95% |
|---:|---:|---:|---:|
{chr(10).join(table)}

Shares exclude silence. Each seed contributes equally. A single repeated
symbol can still vary in timing and source.

### Which changes cost survival?

These are final joint-trained differences in ticks per inhabitant. Positive
values favor the first condition. Dominant95 selects populations on separate
calibration islands. The subset may differ from the evaluation counts above.
If none qualify, only the full group appears.

| Group | Comparison | Seeds | Difference | Exploratory 95% interval |
|---|---|---:|---:|---:|
{chr(10).join(rows)}

Compare collapse against silence to see how much survives with one mark.
Compare it against continuous broadcast to test whether gaps matter.
A small estimated loss alone cannot establish equivalence. Retiming replays
a fixed schedule, so it also removes the ability to react to a changed world.

### When strangers meet

Across {len(pairs)} population pairs, mixed islands differed from their home
controls by {mixed:+.2f} ticks with speech and {quiet:+.2f} in silence.
The difference between those gaps was {gap:+.2f} ticks. Pairs share populations.
A change could reflect movement or compatibility in harvesting as well as signaling.

See the [protocol](../../Silence.md), [profiles](profiles.csv),
[receiver actions](responses.csv) and [contact comparisons](contacts.csv).
"""
    (out/'field-note-17.md').write_text(note,encoding='utf8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    raw = Path('artifacts/G003-B/policies.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE:
        raise ValueError('Expected the published G003-B policies.json')
    policies = json.loads(raw)
    files = 'island island_policy commons apprenticeship_study silence silence_study'.split()
    meta = json.dumps(dict(source=SOURCE,seeds=SEEDS,updates=STEPS,calibration=CAL,count=COUNT,
                           split=SPLIT,python=platform.python_version(),numpy=np.__version__,
                           scipy=scipy.__version__,code={f:hashlib.sha256(Path(f+'.py').read_bytes()).hexdigest()
                                                       for f in files}),sort_keys=True,indent=2)
    cache = Path('runs/G003-C')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = []
    for seed,training,u in itertools.product(SEEDS,('joint','independent'),STEPS):
        x = policies[f'{seed}-{training}'][str(u)]
        if len(x)!=PARAMETERS or not np.isfinite(x).all():
            raise ValueError(seed,training,u)
        jobs.append(((seed,training,u),x,cache))
    def final(s):
        return policies[f'{s}-joint'][str(STEPS[-1])]
    for a,b in itertools.product(SEEDS,repeat=2):
        jobs.append(((a,b),(final(a),final(b)),cache))
    islands, words, responses, mixed, shares = [],[],[],[],{}
    with ProcessPoolExecutor(args.workers) as pool:
        for (key,_,_),result in zip(jobs,pool.map(worker,jobs)):
            if len(key)==2:
                mixed.extend(result)
            else:
                data, profiles, actions, shares[key] = result
                islands.extend(data)
                words.extend(profiles)
                responses.extend(actions)
    seeds, estimates = summarize(islands,shares)
    pairs = contacts(mixed)
    out = args.output
    out.mkdir(parents=True)
    (out/'manifest.json').write_text(meta)
    base = ['seed','training','update']
    measures = ['arm','island',*FIELDS]
    for filename,header,data in [
        ('islands',base+measures,islands),
        ('profiles',base+['event','decisions','speech_rate','top_symbol','share','entropy_bits',
                          'silent',*[f'symbol_{i}' for i in range(1,9)]],words),
        ('responses',base+['inbox','stay','up','down','left','right','eat'],responses),
        ('seeds',base+['a','b','metric','difference'],seeds),
        ('estimates',['training','update','group','a','b','metric','n','mean','low','high'],estimates),
        ('mixed',['first','second',*measures],mixed),
        ('contacts',['first','second','natural_gap','silent_gap','interaction'],pairs)]:
        with (out/(filename+'.csv')).open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(data)
    report(out,words,estimates,pairs)


if __name__=='__main__':
    main()
