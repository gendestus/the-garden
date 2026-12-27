"""G003-B · The Long Apprenticeship. Paired longitudinal exploration."""
import argparse
import csv
import hashlib
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy import stats

from apprenticeship import COUNTS, evaluate
from commons import episode
from commons_study import BATCH, EVAL, METRICS
from island_policy import improve, initialize

SEEDS = tuple(range(3401, 3409))
STEPS = (32, 64, 128, 256, 512, 1024, 2048)
BASE = 128
FIELDS = METRICS + COUNTS
MODES = {'joint':'free', 'cut':'free_cut', 'shuffle':'free_shuffle',
         'blind':'blind', 'independent':'free'}
RATES = dict(wait_length=('waiting','starts'), wait_speech=('wait_marks','waiting'),
             other_speech=('other_marks','other_ripe'), approach=('approaches','opportunities'),
             retry=('retries','waiting'), resolution=('resolved','starts'))


def run(job):
    seed, training, cache = job
    path = cache/f'{seed}-{training}.npz'
    state = initialize(seed)
    log, snapshots = [], {}
    if path.exists():
        with np.load(path, allow_pickle=False) as f:
            state = {k:f[k] for k in state}
            log = [[int(u), s, h] for u,s,h in f['history'].tolist()]
            snapshots = {str(u):f[str(u)] for u in STEPS if u <= len(log)}
    print(seed, training, 'resume', len(log), flush=True)
    for i in range(len(log), STEPS[-1]):
        w, score = episode(seed, state['x'], BATCH, training=='joint', update=i)
        returns = improve(state, w, score, i)
        log.append([i+1, float(returns.mean()), float(w.stats['joint63'].mean())])
        if i+1 in STEPS:
            snapshots[str(i+1)] = state['x'].copy()
        if (i+1)%16 == 0 or i+1 in STEPS:
            tmp = path.with_suffix('.tmp.npz')
            np.savez(tmp, **state, **snapshots, history=np.asarray(log))
            tmp.replace(path)
            if (i+1)%128 == 0 or i+1 in STEPS:
                print(seed, training, i+1, flush=True)
    records = []
    for u in STEPS:
        for arm, mode in MODES.items():
            if (arm == 'independent') != (training == 'independent'):
                continue
            result = cache/f'{seed}-{u}-{arm}.npy'
            if not result.exists():
                w = evaluate(seed, snapshots[str(u)], EVAL, mode)
                tmp = result.with_suffix('.tmp.npy')
                np.save(tmp, np.column_stack([w.stats[k] for k in FIELDS]))
                tmp.replace(result)
            matrix = np.load(result, allow_pickle=False)
            if matrix.shape != (EVAL,len(FIELDS)) or not np.isfinite(matrix).all():
                raise ValueError(result)
            records.extend([seed,u,arm,j,*row] for j,row in enumerate(matrix.tolist()))
    return log, {u:x.tolist() for u,x in snapshots.items()}, records


def seed_metrics(records):
    groups = {}
    for seed,u,arm,j,*values in records:
        group = groups.setdefault((seed,u,arm), {})
        if j in group:
            raise ValueError('Duplicate evaluation')
        group[j] = values
    means = {}
    for key, group in groups.items():
        if set(group) != set(range(EVAL)):
            raise ValueError(key)
        metrics = dict(zip(FIELDS, np.mean(list(group.values()), axis=0)))
        for label,(num,den) in RATES.items():
            metrics[label] = metrics[num]/metrics[den] if metrics[den] else None
        a,b = metrics['wait_speech'], metrics['other_speech']
        metrics['speech_gap'] = None if a is None or b is None else a-b
        means[key] = metrics
    return means


def summarize(means):
    rows = []
    for u in STEPS:
        for seed in SEEDS:
            intact = means[seed,u,'joint']
            for metric, v in intact.items():
                rows.append([u,seed,'joint',metric,v])
            for arm, metric in [('independent','joint63'), ('independent','survival'),
                                ('cut','survival'), ('shuffle','survival'),
                                ('blind','joint63'), ('blind','approach')]:
                a,b = intact[metric], means[seed,u,arm][metric]
                label = 'joint-'+arm
                rows.append([u,seed,label,metric,None if a is None or b is None else a-b])
            for metric in ('survival','joint63'):
                rows.append([u,seed,'joint vs baseline',metric,
                             intact[metric]-means[seed,BASE,'joint'][metric]])
    groups = {}
    for u,seed,label,metric,v in rows:
        group = groups.setdefault((u,label,metric), [])
        if v is not None:
            group.append(v)
    estimates = []
    for key, sample in groups.items():
        n = len(sample)
        mean = np.mean(sample) if n else None
        lo = hi = None
        if n > 1 and np.ptp(sample) > 0:
            width = stats.t.ppf(.975,n-1)*stats.sem(sample)
            lo,hi = mean-width, mean+width
        estimates.append([*key,n,mean,lo,hi])
    return rows, estimates


def chart(out, lookup):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 690">',
           '<rect width="840" height="690" fill="#faf8ef"/>',
           '<g font-family="sans-serif" font-size="15" fill="#213833">',
           '<text x="32" y="35" font-size="23">The Long Apprenticeship</text>',
           '<text x="32" y="62">Paired differences by training update · 95% seed intervals</text>']
    panels = [('joint-independent','joint63','Extra early joint harvests per island after joint training'),
              ('joint-cut','survival','Extra ticks per inhabitant with message delivery intact')]
    for i,(arm,metric,title) in enumerate(panels):
        top = 120+295*i
        series = [lookup[u,arm,metric][1:] for u in STEPS]
        bounds = [0]+[v for triple in series for v in triple if v is not None]
        lo,hi = min(bounds),max(bounds)
        if hi == lo:
            hi = lo+1

        def y(v):
            return top+185*(hi-v)/(hi-lo)

        svg.append(f'<text x="32" y="{top-22}" font-weight="bold">{title}</text>')
        for v in sorted({lo,0,hi}):
            svg.append(f'<text x="78" y="{y(v)+5}" text-anchor="end">{v:.2f}</text>'
                       f'<path d="M90 {y(v)}H808" stroke="#aab8b4"/>')
        points = []
        for j,(u,(mean,low,high)) in enumerate(zip(STEPS,series)):
            x = 120+650*j/(len(STEPS)-1)
            points.append(f'{x},{y(mean)}')
            if low is not None:
                svg.append(f'<path d="M{x} {y(low)}V{y(high)}" stroke="#57918b" stroke-width="4"/>')
            svg.append(f'<circle cx="{x}" cy="{y(mean)}" r="5" fill="#00483f"/>'
                       f'<text x="{x}" y="{top+215}" text-anchor="middle">{u}</text>')
        svg.append('<polyline fill="none" stroke="#00483f" stroke-width="2" points="'
                   +' '.join(points)+'"/>')
    svg.append('<text x="32" y="670">Each step doubles training. Zero means no average difference.</text>')
    (out/'growth.svg').write_text('\n'.join(svg+['</g></svg>']))


def report(out, estimates):
    lookup = {(u,label,m):(n,v,lo,hi) for u,label,m,n,v,lo,hi in estimates}

    chart(out, lookup)

    def fmt(u, metric, label='joint', interval=False):
        n,v,lo,hi = lookup[u,label,metric]
        if v is None:
            return 'NA'
        result = f'{v:.3f}'
        if interval:
            result += f' [{lo:.2f}, {hi:.2f}]' if lo is not None else ' [NA]'
        return result if n == len(SEEDS) else result+f' (n={n})'

    table, behavior = [], []
    for u in STEPS:
        values = [fmt(u,'survival'),fmt(u,'joint63'),fmt(u,'joint63','joint-independent',True),
                  fmt(u,'survival','joint-cut',True),fmt(u,'survival','joint-shuffle',True)]
        table.append(f'| {u} | ' + ' | '.join(values)+' |')
        values = [fmt(u,m) for m in ('wait_length','retry','approach','wait_speech','other_speech')]
        behavior.append(f'| {u} | ' + ' | '.join(values)+' |')
    end = STEPS[-1]
    note = f"""# The Garden · Field Note 16

## The Long Apprenticeship

When the first orchard experiment ended, survival was still rising.
We gave fresh populations the same education and let it run longer.
From update {BASE} to {end}, the joint-trained inhabitants changed by
**{fmt(end,'survival','joint vs baseline',True)} survival ticks** and
**{fmt(end,'joint63','joint vs baseline',True)} early joint harvests**.

![Harvest and delivery effects over training](growth.svg)

### Did the extra practice help?

Survival is per inhabitant. Early harvests count joint events per island
in the first 63 actions. The harvest advantage compares two training histories
under identical joint rules. The last two columns measure survival with
delivery intact minus delivery cut or symbols shuffled.

| Update | Survival | Early harvests | Harvest advantage | Delivery effect | Symbol effect |
|---:|---:|---:|---:|---:|---:|
{chr(10).join(table)}

### What happened after a failed attempt?

Wait length counts additional decisions within reach of the same ripe site.
Retry and speech are fractions of decisions. Approach measures actual movement
toward a nearby waiting inhabitant. Other speech uses ripe joint sites before
a wait begins or where no wait occurs.

| Update | Wait length | Retry | Approach | Speech waiting | Other speech |
|---:|---:|---:|---:|---:|---:|
{chr(10).join(behavior)}

Longer waits could reflect repeated unsuccessful actions. Two neighbors may
approach the same fruit independently. Losing performance when messages are
cut can reflect unfamiliar inputs. Check the shuffled-symbol comparison and
the [seed data](seeds.csv) before interpreting a change as useful signaling.

Brackets show exploratory 95% paired-seed intervals. These checkpoints share
policies and islands. They are not independent replications. See the
[protocol](../../Apprenticeship.md) for denominators and limitations.
"""
    (out/'field-note-16.md').write_text(note, encoding='utf8')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    files = 'island island_policy signaling commons commons_study apprenticeship apprenticeship_study'
    meta = json.dumps(dict(seeds=SEEDS, checkpoints=STEPS, batch=BATCH, evaluation=EVAL,
                           numpy=np.__version__, scipy=scipy.__version__, python=platform.python_version(),
                           code={s:hashlib.sha256(Path(s+'.py').read_bytes()).hexdigest()
                                 for s in files.split()}), sort_keys=True, indent=2)
    cache = Path('runs/G003-B')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    jobs = [(s,a,cache) for s in SEEDS for a in ('joint','independent')]
    history, records, policies = [], [], {}
    with ProcessPoolExecutor(args.workers) as pool:
        for (seed,arm,_),(log,weights,rows) in zip(jobs,pool.map(run,jobs)):
            history.extend([seed,arm,*line] for line in log)
            policies[f'{seed}-{arm}'] = weights
            records.extend(rows)
    means = seed_metrics(records)
    seeds, estimates = summarize(means)
    out = args.output
    out.mkdir(parents=True)
    (out/'manifest.json').write_text(meta)
    (out/'policies.json').write_text(json.dumps(policies,sort_keys=True,allow_nan=False))
    for file, header, data in [
        ('training',['seed','training','update','survival','joint63'],history),
        ('islands',['seed','update','arm','island',*FIELDS],records),
        ('seeds',['update','seed','comparison','metric','value'],seeds),
        ('estimates',['update','comparison','metric','n','mean','low','high'],estimates)]:
        with (out/(file+'.csv')).open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(data)
    report(out,estimates)


if __name__ == '__main__':
    main()
