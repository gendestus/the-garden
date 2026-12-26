"""G001-B. Frozen-policy transfer, without loading or retraining checkpoints."""
import argparse
import csv
import hashlib
import json
import tempfile
from pathlib import Path

import numpy as np

from report import read
from signaling import EVAL, rng, sample


def load_study(root):
    counts = read(root / 'confirm.csv')
    tables, commits = [], set()
    digest = hashlib.sha256()

    def read_json(path):
        raw = path.read_bytes()
        digest.update(raw.replace(b"\r\n", b"\n"))
        return json.loads(raw)

    digest.update((root / 'confirm.csv').read_bytes().replace(b'\r\n', b'\n'))
    for seed, (intact, shuffled, cut) in counts.items():
        folder = root / 'populations' / str(seed)
        for arm, hits in [('connected', dict(intact=intact, shuffled=shuffled)),
                          ('cut', dict(cut=cut))]:
            record = read_json(folder / arm / 'manifest.json')
            config = record['config']
            expected = dict(seed=seed, arm=arm, stage='confirm', protocol='G001 1.0',
                            evaluation=EVAL, updates=1024, dirty_diff='')
            checks = config['checks']
            if (record['status'] != 'complete' or record['hits'] != hits or
                    any(config[k] != v for k, v in expected.items()) or
                    checks['resume'] != 'passed' or checks['oracle'] != 1 or
                    checks['isolation_cases'] != 32 or
                    any(not .24 <= checks['controls'][k] <= .26 for k in ('fixed','shuffle','noise'))):
                raise ValueError(f'Invalid provenance or controls for {folder}/{arm}')
            commits.add(config['commit'])
        pair = read_json(folder / 'connected/tables.json')
        sender, receiver = [np.array(pair[k], dtype=float) for k in ('sender','receiver')]
        for p, shape in [(sender, (4,8)), (receiver, (8,4))]:
            if (p.shape != shape or not np.isfinite(p).all() or np.any(p < 0)
                    or np.any(p > 1) or np.max(abs(p.sum(axis=1)-1)) > 1e-6):
                raise ValueError(f'Invalid policy for {seed}')
            p /= p.sum(axis=1, keepdims=True)
        expected = np.trace(sender @ receiver) / 4
        recorded = read_json(folder / 'connected/mechanism.json')['expected_accuracy']
        if not (abs(recorded-expected) <= 1e-6 and abs(expected-intact/EVAL) <= .04):
            raise ValueError(f'Mechanism mismatch for {seed}')
        tables.append((sender, receiver))
    controls = np.array(list(counts.values()))[:,1:] / EVAL
    if (len(commits) != 1 or np.any(abs(controls-.25) > .04)
            or np.any(abs(controls.mean(axis=0)-.25) > .01)):
        raise ValueError('Mixed revisions or control outside protocol tolerance')
    return list(counts), tables, dict(training_commit=commits.pop(), inputs_sha256=digest.hexdigest())


def compare(seeds, pairs):
    size = len(pairs)
    exact = np.empty((size, size))
    hits = np.empty((size, size), dtype=int)
    for i, (sender, _) in enumerate(pairs):
        # Split 4 is disjoint from training, evaluation and G000.
        def stream(name):
            return rng(seeds[i], 4, 0, name)
        targets = stream('target').integers(4, size=EVAL)
        marks = sample(sender, targets, stream('emit').random(EVAL))
        uniforms = stream('choose').random(EVAL)
        for j, (_, receiver) in enumerate(pairs):
            exact[i,j] = np.trace(sender @ receiver) / 4
            hits[i,j] = np.count_nonzero(sample(receiver, marks, uniforms) == targets)
    return exact, hits


def heatmap(seeds, matrix):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1140 1090">',
           '<title>G001-B · Expected success by sender and receiver</title>',
           '<rect width="100%" height="100%" fill="#faf9f4"/>',
           '<g font-family="sans-serif" fill="#183744">',
           '<text x="46" y="44" font-size="24">The Garden   /   G001-B     A stranger takes the other seat</text>',
           '<text x="46" y="78">Expected success (%)   ·   Sender down, receiver across   ·   Chance 25%   ·   Original partners outlined</text>']
    for i, seed in enumerate(seeds):
        svg.append(f'<text x="61" y="{141+i*39}" font-size="14">{seed}</text>')
        svg.append(f'<text x="{134+i*41}" y="107" text-anchor="middle" font-size="14">{seed}</text>')
        for j, rate in enumerate(matrix[i]):
            x, y = 114+j*41, 117+i*39
            # Diverge at chance, with independent scales on either side.
            color = [172, 70, 27] if rate < .25 else [7, 89, 94]
            t = abs(rate-.25) / (.25 if rate < .25 else .75)
            fill = '#' + ''.join(f'{round(246*(1-t)+c*t):02x}' for c in color)
            ink = 'white' if t > .66 else '#142735'
            border = '#172638' if i == j else 'none'
            svg.append(f'<g><title>{seed} → {seeds[j]} · {rate:.3%}</title>'
                       f'<rect x="{x}" y="{y}" width="39" height="37" fill="{fill}" stroke="{border}" stroke-width="2"/>'
                       f'<text x="{x+20}" y="{y+23}" text-anchor="middle" font-size="13" fill="{ink}">{100*rate:.0f}</text></g>')
    svg.append('<text x="46" y="1076">Rust below chance   ·   Cream at chance   ·   Teal above chance   ·   Cells rounded to whole percentages</text></g></svg>')
    return '\n'.join(svg)


def generate(root, out):
    seeds, pairs, meta = load_study(root)
    exact, hits = compare(seeds, pairs)
    rows = np.arange(len(seeds))
    next_col = (rows+1) % len(seeds)
    strangers = exact[~np.eye(len(seeds), dtype=bool)]
    with (out/'compatibility.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['sender','receiver','relationship','expected_accuracy','hits','trials'])
        for i, j in np.ndindex(exact.shape):
            relation = 'original' if i == j else 'next' if j == next_col[i] else 'other'
            writer.writerow([seeds[i], seeds[j], relation, exact[i,j], hits[i,j], EVAL])
    (out/'heatmap.svg').write_text(heatmap(seeds, exact), encoding='utf8')
    meta.update(study='G001-B v1', numpy=np.__version__, seeds=seeds, split=4,
                trials_per_cell=EVAL, rng='PCG64', original=float(exact.diagonal().mean()),
                next_seed=float(exact[rows,next_col].mean()), strangers=float(strangers.mean()))
    (out/'summary.json').write_text(json.dumps(meta, indent=2)+'\n')
    sender, familiar = pairs[0]
    visitor = pairs[1][1]
    mark = int(sender[0].argmax())
    def extreme(best):
        candidates = [(exact[i,j], i, j) for i, j in np.ndindex(exact.shape) if i != j]
        _, i, j = best(candidates)
        return f"Sender {seeds[i]} and receiver {seeds[j]} found food {hits[i,j]:,} times"

    note = f"""# The Garden · Field Note 04
## A stranger takes the other seat

Imagine the food is on patch zero. The sender from 1001 presses button {mark} about {sender[0,mark]:.1%} of the time. Given that mark, its usual partner picks patch zero with probability {familiar[mark,0]:.2%}. The visitor from 1002 picks it with probability {visitor[mark,0]:.2%}.

I chose the first two seeds, the first patch and its most likely mark to make this example reproducible. These probabilities come directly from the frozen learners.

I moved each receiver one seat around a circle, wrapping the last seat back to the first. On 8,192 fresh trials per sender, the original partners scored {hits.diagonal().mean()/EVAL:.2%}. After the switch they scored {hits[rows,next_col].mean()/EVAL:.2%}. Blind guessing averages 25%.

Then I tried every possible introduction. With only four patches and eight marks I could calculate the exact chance of a meal by following every path from patch to mark to choice.

![Expected success for each pairing](heatmap.svg)

Across the 552 unfamiliar pairings the expected success rate averaged {strangers.mean():.2%}, ranging from {strangers.min():.2%} to {strangers.max():.2%}. Original partners averaged {meta['original']:.2%}. The same 24 senders and receivers appear repeatedly, so these cells share evidence.

The two extremes are worth a closer look. {extreme(max)} in 8,192 attempts. {extreme(min)} in just as many. I picked these two after ranking the unfamiliar pairs by expected accuracy.

A successful introduction can happen because two learners happened to assign the same button to the same patch. What would it take for partners who disagree to work out a new convention?

*Exploratory G001-B analysis of frozen G001 policies. No retraining. [Pair-level data](compatibility.csv) · [Run details](summary.json). Draft prepared with ChatGPT.*
"""
    (out/'field-note-04.md').write_text(note, encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path('artifacts/G001'))
    parser.add_argument('--output', type=Path, default=Path('runs/G001-B'))
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Output exists. Choose a fresh --output directory.')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as temp:
        result = Path(temp)/'result'
        result.mkdir()
        generate(args.source, result)
        result.rename(args.output)
    print(args.output)
