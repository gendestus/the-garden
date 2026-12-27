"""Collect G002-C from the published G002-B controllers."""
import argparse
import csv
import hashlib
import itertools
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from company import ARMS, run
from island_policy import N, PARAMETERS, improve, initialize
from winter import LEVELS, LAYOUTS, PRICES
from winter_study import SEEDS

SOURCE = '7299b1e059819cb32cbfae86e7d13bac901c7ea037737fa0b0434f65eab2fa34'
UPDATES, BATCH, EVAL = 64, 32, 48
KEYS = list(itertools.product(SEEDS, LEVELS, LAYOUTS, PRICES))
FIELDS = 'focal_meals seen toward away near_food taken'.split()


def name(key):
    return '-'.join(map(str, key))


def worker(job):
    key, initial, cache = job
    path = cache/(name(key)+'.json')
    if path.exists():
        return json.loads(path.read_text())
    print('G002-C', *key, flush=True)
    rows, history, adapted = [], [], {}
    stages = ('frozen', '100', 'dry') if key[1] == 12 and key[3] == .25 else ('frozen',)
    for stage in stages:
        state = initialize(key[0])
        state['x'] = np.array(initial, dtype=float)
        if stage != 'frozen':
            for i in range(UPDATES):
                w, scores = run(key, state['x'], stage, BATCH, update=i)
                # improve averages over N agents. Here only one receives credit.
                returns = improve(state, w, N*scores, i)
                history.append([*key, stage, i+1, float(returns.mean())])
            adapted[name(key)+'-'+stage] = state['x'].tolist()
        for arm in ARMS if stage == 'frozen' else ('000', '100', 'dry'):
            w, _ = run(key, state['x'], arm, EVAL)
            for j in range(EVAL):
                stats = [int(w.stats[k][j]) for k in FIELDS]
                if arm == 'peers':
                    stats[-1] = int(w.stats['meals'][j])-stats[0]
                rows.append([*key, stage, arm, j, int(w.lifetime[j, 0]), *stats])
    result = rows, history, adapted
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(result, allow_nan=False))
    tmp.replace(path)
    return result


def contrasts(rows):
    data = {}
    for seed, sites, layout, price, stage, arm, j, life, *stats in rows:
        group = data.setdefault((seed, sites, layout, price), {})
        group.setdefault((stage, arm), []).append([j, life, *stats])
    for key, group in data.items():
        def value(arm, stage='frozen'):
            matrix = np.asarray(group[stage, arm])
            np.testing.assert_array_equal(matrix[:, 0], np.arange(EVAL))
            return matrix[:, 1].mean()

        def rate(arm, col):
            totals = np.sum(group['frozen', arm], axis=0)
            return totals[col]/totals[3] if totals[3] else None

        for a, b in [('100','000'), ('100','random'), ('100','dry'), ('dry','000'),
                     ('111','011'), ('110','100'), ('101','100'), ('peers','000')]:
            yield [*key, a+'-'+b, value(a)-value(b)]
        for bit, label in enumerate(('visibility', 'blocking', 'consumption')):
            differences = [value(a[:bit]+'1'+a[bit+1:])-value(a)
                           for a in ARMS[:8] if a[bit] == '0']
            yield [*key, label, np.mean(differences)]
        for arm in ('100','random','dry','111','011'):
            for col, label in [(4,'approach'), (5,'withdraw'), (6,'food')]:
                yield [*key, label+'_'+arm, rate(arm, col)]
        if ('dry', 'dry') in group:
            def penalty(stage):
                return value('dry', stage)-value('000', stage)
            yield [*key, 'initial_gap', penalty('frozen')]
            yield [*key, 'adapted_gap', penalty('dry')]
            yield [*key, 'practice_gap', penalty('100')]
            yield [*key, 'specific', penalty('dry')-penalty('100')]
            yield [*key, 'absolute', value('dry','dry')-value('dry','100')]


def report(out, effects):
    def by_seed(layout, metric):
        groups = [[v for s, _, l, _, m, v in effects
                   if s == seed and l == layout and m == metric and v is not None]
                  for seed in SEEDS]
        return [np.mean(g) for g in groups if g]

    def mean(layout, metric):
        values = by_seed(layout, metric)
        return f'{np.mean(values):+.2f}' if values else 'NA'

    metrics = [('100-000','Foragers minus solitude'), ('100-random','Foragers minus walkers'),
               ('100-dry','Foragers minus dry guides'), ('dry-000','Dry guides minus solitude'),
               ('111-011','Seeing competitors'), ('visibility','Visibility across conditions'),
               ('blocking','Blocking across conditions'), ('consumption','Consumption across conditions'),
               ('peers-000','Learned peers minus solitude'), ('initial_gap','Dry minus solo before training'),
               ('adapted_gap','Dry minus solo after dry training'),
               ('practice_gap','Dry minus solo after forager training'),
               ('specific','Difference between those trained gaps'),
               ('absolute','Dry test after dry vs forager training')]
    table = '\n'.join(f'| {label} | {mean("clustered", m)} | {mean("dispersed", m)} |'
                      for m, label in metrics)
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 820 440">',
           '<rect width="820" height="440" fill="#f8f6ef"/>',
           '<g font-family="sans-serif" fill="#203d36" font-size="16">',
           '<text x="25" y="36" font-size="22">What did company cost?  ·  Change in survival ticks</text>',
           '<text x="25" y="68">Each dot is one training seed. Left of zero means shorter survival.</text>']
    series = [(label, l, by_seed(l, m)) for m, label in metrics[:5] for l in reversed(LAYOUTS)]
    extent = max(1, np.ceil(max(abs(v) for _, _, values in series for v in values)))
    svg.append(f'<text x="405" y="102">−{extent:g}</text><text x="592" y="102">0</text>'
               f'<text x="760" y="102">+{extent:g}</text><path d="M597 110V423" stroke="#888"/>')
    for i, (label, layout, values) in enumerate(series):
        y = 130+i*31
        color = '#086356' if layout == 'clustered' else '#994420'
        svg.append(f'<text x="25" y="{y}">{label}</text><text x="275" y="{y}" fill="{color}">{layout}</text>')
        for j, v in enumerate(values):
            svg.append(f'<circle cx="{597+175*v/extent:.2f}" cy="{y-12+5*j}" r="3" fill="{color}"/>')
    (out/'company.svg').write_text('\n'.join(svg+['</g></svg>']))
    c = by_seed('clustered', '100-000')
    lines = []
    for l in LAYOUTS:
        def pct(m):
            v = by_seed(l, m)
            return f'{100*np.mean(v):.1f}%' if v else 'NA'
        lines.append(f'In {l} terrain, food was in view on {pct("food_100")} of encounters with '
                     f'foragers, {pct("food_random")} with walkers and {pct("food_dry")} with dry guides. '
                     f'With visible competitors, inhabitants attempted to close the distance on '
                     f'{pct("approach_111")} of nearby ticks and widen it on {pct("withdraw_111")}. '
                     f'With the same competition rules and invisible bodies those rates were '
                     f'{pct("approach_011")} and {pct("withdraw_011")}.')
    note = f"""# The Garden · Field Note 12

## The Company We Keep

A neighbor arrives at a patch of food and waits. You can see the neighbor.
You can walk through it. It will leave every meal for you.

We took the inhabitants of The Long Winter and gave them that neighbor.
In clustered terrain the average change from solitude was **{mean('clustered','100-000')} survival ticks**.
Foragers improved the mean in {sum(v > 0 for v in c)} of {len(c)} training seeds.
Against a wandering neighbor the difference was {mean('clustered','100-random')} ticks.
Against a neighbor visiting empty patches it was {mean('clustered','100-dry')}.

![Paired survival differences by seed](company.svg)

### Did the neighbors point anywhere useful?

{lines[1]}

{lines[0]}

These are local snapshots. A policy can respond to a stationary body.
The observations cannot establish that it tracked a particular neighbor over time.

### What happened when the guides were wrong?

We gave two copies of each selected policy equal practice. One lived with guides
visiting empty patches. The other lived with guides visiting renewable patches.
Both then faced the same empty destinations. The last two rows separate a change
relative to solitude from a change in actual survival. A better relative score
can come from getting worse alone.

| Change in focal survival ticks | Clustered | Dispersed |
|---|---:|---:|
{table}

The final five rows cover only the 12-site, quarter-price training histories.
All other rows average the nine histories per layout within each of four seeds.
One island lasts at most 512 ticks. The seeds are the replication units.
The learned peers can die, while the scripted neighbors persist.
See the [protocol](../../Company.md) and [individual contrasts](contrasts.csv).
"""
    (out/'field-note-12.md').write_text(note, encoding='utf8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workers', type=int, default=4)
    args = parser.parse_args()
    raw = Path('artifacts/G002-B/policies.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError('Expected the published G002-B policies.json')
    policies = json.loads(raw)
    for key in KEYS:
        x = np.asarray(policies[name(key)])
        if x.shape != (PARAMETERS,) or not np.isfinite(x).all():
            raise ValueError(key)
    files = 'island island_policy signaling winter winter_study company company_study'.split()
    manifest = dict(source=SOURCE, updates=UPDATES, batch=BATCH, evaluation=EVAL,
                    python=platform.python_version(), numpy=np.__version__,
                    code={p:hashlib.sha256(Path(p+'.py').read_bytes()).hexdigest() for p in files})
    meta = json.dumps(manifest, indent=2, sort_keys=True)
    cache = Path('runs/G002-C')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    rows, log, weights = [], [], {}
    with ProcessPoolExecutor(args.workers) as pool:
        for records, training, learned in pool.map(worker, [(k, policies[name(k)], cache) for k in KEYS]):
            rows.extend(records)
            log.extend(training)
            weights.update(learned)
    effects = list(contrasts(rows))
    out = args.output
    out.mkdir(parents=True)
    for filename, header, data in [
            ('islands', ['stage','arm','island','lifetime',*FIELDS], rows),
            ('training', ['stage','update','mean_lifetime'], log),
            ('contrasts', ['metric','value'], effects)]:
        with (out/(filename+'.csv')).open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['seed','sites','layout','price',*header])
            writer.writerows(data)
    (out/'adapted.json').write_text(json.dumps(weights, sort_keys=True))
    (out/'manifest.json').write_text(meta)
    report(out, effects)


if __name__ == '__main__':
    main()
