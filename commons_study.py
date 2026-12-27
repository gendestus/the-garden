"""G003 pilot, variance-based sample plan and independent confirmation."""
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

from commons import N, episode
from island_policy import improve, initialize

PILOT = tuple(range(3101, 3109))
UPDATES, BATCH, EVAL = 128, 8, 32
MINIMUM, LIMIT = 24, 128
TARGET, POWER = 1.0, .8
METRICS = ('joint63', 'survival', 'berry', 'tree', 'large', 'attempts',
           'failed_quorum', 'meals', 'emitted', 'delivered', 'altered')
# First two entries are the fixed sequence of confirmatory tests.
TESTS = [
    ('joint harvesting', 'joint', 'independent', 'joint63', TARGET),
    ('message delivery', 'joint', 'cut', 'survival', 5.),
    ('training survival', 'joint', 'independent', 'survival', None),
    ('symbol shuffle', 'joint', 'shuffle', 'survival', None),
    ('all cues removed', 'joint', 'blind', 'joint63', None),
    ('untrained baseline', 'joint', 'initial', 'joint63', None),
]


def train(seed, joint, cache):
    path = cache/f'{seed}-{int(joint)}.npz'
    state, log = initialize(seed), []
    if path.exists():
        with np.load(path, allow_pickle=False) as saved:
            state = {key:saved[key] for key in state}
            log = [[int(i), a, b] for i, a, b in saved["history"].tolist()]
    print('G003', seed, 'joint' if joint else 'independent', len(log), flush=True)
    for i in range(len(log), UPDATES):
        w, scores = episode(seed, state['x'], BATCH, joint, update=i)
        returns = improve(state, w, scores, i)
        log.append([i+1, float(returns.mean()), float(w.stats['joint63'].mean())])
        if (i+1)%16 == 0 or i+1 == UPDATES:
            tmp = path.with_suffix('.tmp.npz')
            np.savez(tmp, **state, history=np.array(log))
            tmp.replace(path)
    return state['x'], log


def worker(job):
    seed, cache = job
    weights, history, islands = {}, [], []
    for label in ('joint','independent'):
        x, log = train(seed, label == 'joint', cache)
        weights[label] = x.tolist()
        history.extend([seed,label,*line] for line in log)
    for label, origin, mode in [('joint','joint','free'), ('independent','independent','free'),
                                ('initial',None,'free'), ('cut','joint','free_cut'),
                                ('shuffle','joint','free_shuffle'), ('blind','joint','blind')]:
        x = initialize(seed)['x'] if origin is None else np.array(weights[origin])
        w, _ = episode(seed, x, EVAL, mode=mode)
        w.stats['survival'] = w.lifetime.mean(1)
        for j in range(EVAL):
            islands.append([seed,label,j,*[float(w.stats[m][j]) for m in METRICS]])
    return weights, history, islands


def differences(islands, seeds):
    values = {}
    for seed, arm, j, *metrics in islands:
        key = (seed, arm, j)
        if key in values:
            raise ValueError('Duplicate island')
        values[key] = np.array(metrics)
    rows = []
    for seed in seeds:
        for label, a, b, metric, _ in TESTS:
            i = METRICS.index(metric)
            delta = [values[seed,a,j][i]-values[seed,b,j][i] for j in range(EVAL)]
            rows.append([seed,label,float(np.mean(delta))])
    return rows


def plan(deltas):
    # Use an upper 80% confidence bound on the pilot SD to hedge estimation error.
    sd = float(np.std(deltas, ddof=1))
    df = len(deltas)-1
    upper = sd*np.sqrt(df/stats.chi2.ppf(.2, df))
    if not np.isfinite(upper) or upper <= 0:
        return dict(sd=sd, count=None, reason='Pilot variance unavailable')
    for n in range(MINIMUM, LIMIT+1):
        cutoff = stats.t.ppf(.975, n-1)
        shift = TARGET*np.sqrt(n)/upper
        power = stats.nct.sf(cutoff,n-1,shift)+stats.nct.cdf(-cutoff,n-1,shift)
        if power >= POWER:
            return dict(sd=sd, upper_sd=float(upper), count=n, power=float(power))
    return dict(sd=sd, upper_sd=float(upper), count=None, reason='Over seed budget')


def summarize(rows, pilot):
    result = []
    gate = not pilot
    for label, _, _, metric, threshold in TESTS:
        x = np.array([d for _, name, d in rows if name == label])
        mu, se = float(x.mean()), float(stats.sem(x))
        low = high = p = None
        if se > 0:
            width = float(stats.t.ppf(.975,len(x)-1)*se)
            low, high = mu-width, mu+width
            p = float(2*stats.t.sf(abs(mu/se),len(x)-1))
        status = 'exploratory'
        if threshold is not None and not pilot:
            if not gate:
                status = 'gate closed'
            elif p is None:
                status = 'inconclusive'
            elif p < .05 and mu >= threshold:
                status = 'supported'
            else:
                status = 'prediction not met'
            gate = status == 'supported'
        result.append([label, metric, mu, low, high, p, threshold, status])
    return result


def provenance():
    files = ('commons','commons_study','island','island_policy','signaling')
    return dict(code={p:hashlib.sha256(Path(p+'.py').read_bytes()).hexdigest() for p in files},
                python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__,
                updates=UPDATES, batch=BATCH, evaluation=EVAL, target=TARGET, power=POWER)


def pilot_plan(root, meta):
    if json.loads((root/'manifest.json').read_text()) != dict(meta, seeds=list(PILOT)):
        raise ValueError('Pilot configuration differs from confirmation')
    with (root/'seeds.csv').open(newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['comparison']==TESTS[0][0]]
    if [int(r['seed']) for r in rows] != list(PILOT):
        raise ValueError('Incomplete pilot')
    design = plan([float(r['difference']) for r in rows])
    if design != json.loads((root/'plan.json').read_text()):
        raise ValueError('Pilot plan differs from computed sample size')
    if design['count'] is None:
        raise ValueError('Review pilot before confirmation: '+design['reason'])
    return design


def report(out, pilot, results, design, count):
    def fmt(v):
        return 'NA' if v is None else f'{v:.4g}'
    table = '\n'.join(f'| {name} | {metric} | {fmt(mu)} | {fmt(lo)} to {fmt(hi)} | '
                      f'{fmt(p)} | {status} |'
                      for name,metric,mu,lo,hi,p,_,status in results)
    if pilot:
        verdict = ('The variance estimate calls for '+str(design['count'])+' fresh seed pairs.'
                   if design['count'] else 'Pause for review. '+design['reason']+'.')
        verdict += ' The pilot cannot confirm either prediction.'
    else:
        verdict = ('The joint harvest prediction was '+results[0][-1]+
                   '. The message delivery result was classified as '+results[1][-1]+'.')
    number = 14 if pilot else 15
    note = f"""# The Garden · Field Note {number}

## The First Commons · {'Pilot' if pilot else 'Confirmation'}

Two inhabitants reach a tree. Either can try to harvest it. Neither can
eat unless both try on the same tick. We gave a second population practice
in a world where one inhabitant could harvest that same tree alone.
Then we put both populations under the joint rules.

Across {count} paired training seeds, the joint-trained population completed
{results[0][2]:+.3f} more joint harvests per island in the first 63 ticks
than the independently trained control. With messages delivered, its
mean survival changed by {results[1][2]:+.3f} ticks compared with cutting delivery.

{verdict}

| Comparison | Outcome | Difference | 95% interval | Two-sided p | Status |
|---|---|---:|---:|---:|---|
{table}

All differences start with the intact joint-trained population. The unit
of replication is a paired training seed. Exploratory intervals and p-values
are unadjusted. NA marks zero estimated variance. A closed gate leaves
the communication prediction untested.

A harvest can succeed when two independent foragers happen to act together.
Training could change crowding or persistence. Losing survival when delivery
is cut could reflect sensitivity to unfamiliar inputs. Neither result alone
establishes shared intent or a vocabulary. See the [protocol](../../Commons.md)
and [seed differences](seeds.csv).
"""
    (out/f'field-note-{number}.md').write_text(note, encoding='utf8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('study', choices=['G003-pilot','G003'])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    pilot = args.study == 'G003-pilot'
    meta = provenance()
    if pilot:
        seeds = PILOT
    else:
        design = pilot_plan(Path('artifacts/G003-pilot'), meta)
        seeds = range(3201, 3201+design['count'])
    meta['seeds'] = list(seeds)
    cache = Path('runs')/args.study/hashlib.sha256(json.dumps(meta).encode()).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    policies, logs, islands = {}, [], []
    with ProcessPoolExecutor(args.workers) as pool:
        for seed, (weights, log, records) in zip(seeds, pool.map(worker, [(s,cache) for s in seeds])):
            policies[seed] = weights
            logs.extend(log)
            islands.extend(records)
    rows = differences(islands, seeds)
    results = summarize(rows, pilot)
    if pilot:
        design = plan([d for _, label, d in rows if label == TESTS[0][0]])
    out = args.output
    out.mkdir(parents=True)
    for name, obj in [('manifest',meta),('plan',design),('policies',policies)]:
        (out/(name+'.json')).write_text(json.dumps(obj, sort_keys=True, allow_nan=False))
    for name, header, data in [
            ('islands',['seed','arm','island',*METRICS],islands),
            ('training',['seed','training','update','survival','joint63'],logs),
            ('seeds',['seed','comparison','difference'],rows),
            ('estimates',['comparison','metric','mean','low','high','p','minimum','status'],results)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(data)
    report(out,pilot,results,design,len(seeds))


if __name__ == '__main__':
    main()
