"""Collect G002-D and write Field Note 13."""
import argparse
import csv
import hashlib
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from company_study import KEYS, SOURCE, name
from compass import ARMS, FIELDS, trial
from island_policy import PARAMETERS
from winter import LAYOUTS
from winter_study import SEEDS

COUNT, SPLIT = 96, 51
PAIRS = [('random', a) for a in ARMS if a != 'random'] + [
    (a, 'solo') for a in ARMS[2:]]
METRICS = 'lifetime unique63 moves63 revisits63 loops63 discoveries63'.split()


def worker(job):
    key, weights, cache = job
    path = cache/(name(key)+'.npy')
    if path.exists():
        return np.load(path, allow_pickle=False)
    print('G002-D', *key, flush=True)
    data = np.stack([trial(key, weights, arm, COUNT, SPLIT) for arm in ARMS])
    tmp = path.with_suffix('.tmp.npy')
    np.save(tmp, data)
    tmp.replace(path)
    return data


def contrasts(data):
    def col(arm, field):
        return data[ARMS.index(arm), :, FIELDS.index(field)]

    for a, b in PAIRS:
        values = [(col(a, k)-col(b, k)).mean() for k in METRICS]
        extra = []
        for numerator, denominator in [('revisits63','moves63'), ('gap_distance','gaps')]:
            def rate(arm):
                n = col(arm, denominator).sum()
                return col(arm, numerator).sum()/n if n else None
            x, y = rate(a), rate(b)
            extra.append(None if x is None or y is None else x-y)
        post = None
        n = 0
        if not {a,b}.intersection(('stationary','teleport')):
            np.testing.assert_array_equal(col(a,'first_encounter'), col(b,'first_encounter'))
            eligible = col(a,'post64') >= 0
            n = int(eligible.sum())
            if n:
                post = (col(a,'post64')-col(b,'post64'))[eligible].mean()
        yield [a, b, *values, *extra, n, post]


def publish(out, effects):
    series = []
    table = []
    for layout in reversed(LAYOUTS):
        for a,b in PAIRS:
            means = []
            for seed in SEEDS:
                subset = [row[6:12] for row in effects if row[0] == seed and
                          row[2] == layout and row[4:6] == [a,b]]
                mean = np.mean(subset, axis=0)
                means.append(mean)
                series.append([layout, seed, a, b, *mean])
            if a == 'random' or b == 'solo':
                life, cells, moves, returns, loops, food = np.mean(means, axis=0)
                table.append(f'| {layout} | {a} − {b} | {life:+.2f} | {cells:+.2f} | '
                             f'{moves:+.2f} | {returns:+.2f} | {loops:+.2f} | {food:+.2f} |')
    with (out/'seeds.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['layout','seed','a','b',*METRICS])
        writer.writerows(series)
    primary = np.array([r[4:] for r in series if r[0]=='dispersed' and r[2:4]==['random','solo']])
    life, cells, _, _, loops, food = primary.mean(0)
    note = f"""# The Garden · Field Note 13

## The Accidental Compass

In [The Company We Keep](../G002-C/field-note-12.md), wandering ghosts
gave inhabitants of dispersed islands an average of 9.31 extra ticks.
Could dodging a stranger help an inhabitant find new ground?

On fresh dispersed islands the survival difference was **{life:+.2f} ticks**.
It was positive in {(primary[:,0]>0).sum()} of {len(primary)} training seeds.
During the first 63 steps, when everyone had the same time to explore,
the difference was **{cells:+.2f} distinct cells**, {loops:+.2f} ticks
in short cycles and {food:+.2f} newly sighted food sites.

![Paired changes by seed](compass.svg)

### Does direction matter?

Read each row as the first condition minus the second. Survival covers
the full episode. All other columns stop at step 63. Returns count moves
into previously visited cells. Food counts distinct ripe sites seen.

| Habitat | Comparison | Survival | Cells | Moves | Returns | Loop ticks | Food |
|---|---|---:|---:|---:|---:|---:|---:|
{chr(10).join(table)}

If random beats solitude but performs similarly to noise, a disturbance
may suffice. A directional explanation gains support if the advantage also
shrinks when we remove or reverse the response to nearby bodies.
More cells alone could simply mean more moves. Check the revisit fractions
in [contrasts.csv](contrasts.csv).

These are new maps for the same four training seeds. See [seed differences](seeds.csv)
and the [protocol](../../Compass.md) before drawing conclusions about generality.
"""
    (out/'field-note-13.md').write_text(note, encoding='utf8')
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 310">',
           '<rect width="800" height="310" fill="#faf7ee"/>',
           '<g fill="#224439" font-family="sans-serif" font-size="17">',
           '<text x="24" y="34">Dispersed islands · wandering ghosts minus solitude by training seed</text>']
    for j, label in enumerate(('Survival ticks','Distinct cells at step 63')):
        center = 230+360*j
        svg.append(f'<text x="{center}" y="78" text-anchor="middle">{label}</text>'
                   f'<path d="M{center} 92v195" stroke="#999"/>')
        scale = 108/max(.01, max(abs(primary[:,j])))
        for i, seed in enumerate(SEEDS):
            value, y = primary[i,j], 120+i*48
            if j == 0:
                svg.append(f'<text x="24" y="{y+5}">{seed}</text>')
            x = center+value*scale
            color = '#a94426' if value < 0 else '#087665'
            svg.append(f'<path d="M{center} {y}H{x}" stroke="{color}" stroke-width="12"/>'
                       f'<text x="{x+8 if value>=0 else x-65}" y="{y+5}">{value:+.2f}</text>')
    (out/'compass.svg').write_text('\n'.join(svg+['</g></svg>']))


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--workers', type=int, default=4)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    raw = Path('artifacts/G002-B/policies.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE:
        raise ValueError('Expected original G002-B policies.json')
    policies = json.loads(raw)
    for key in KEYS:
        x = np.asarray(policies[name(key)])
        if x.shape != (PARAMETERS,) or not np.isfinite(x).all():
            raise ValueError(key)
    files = 'island island_policy winter winter_study company company_study compass compass_study'.split()
    meta = json.dumps(dict(source=SOURCE, count=COUNT, split=SPLIT, numpy=np.__version__,
                           python=platform.python_version(), arms=ARMS,
                           code={s:hashlib.sha256(Path(s+'.py').read_bytes()).hexdigest()
                                 for s in files}), sort_keys=True, indent=2)
    cache = Path('runs/G002-D')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True, exist_ok=True)
    out = args.output
    out.mkdir(parents=True)
    (out/'manifest.json').write_text(meta)
    base = ['seed','sites','layout','price']
    effects = []
    with ProcessPoolExecutor(args.workers) as pool, (out/'islands.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([*base,'arm','island',*FIELDS])
        jobs = [(k, policies[name(k)], cache) for k in KEYS]
        for key, data in zip(KEYS, pool.map(worker, jobs)):
            if data.shape != (len(ARMS), COUNT, len(FIELDS)):
                raise ValueError(key)
            for arm, matrix in zip(ARMS, data):
                writer.writerows([*key, arm, i, *row] for i, row in enumerate(matrix))
            effects.extend([*key, *row] for row in contrasts(data))
    with (out/'contrasts.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([*base,'a','b',*METRICS,'revisit_fraction63','distance_per_gap',
                         'paired_encounters','post64'])
        writer.writerows(effects)
    publish(out, effects)


if __name__ == '__main__':
    main()
