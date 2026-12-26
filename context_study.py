"""Run both G001-E tasks and create a reviewable release."""
import argparse
import csv
import hashlib
import json
import platform
import tempfile
from pathlib import Path

import numpy as np

from speakers import ARMS, BATCH, EVAL, LENGTH, OFFSETS, STEPS, WIDTH, evaluate, learn
from transfer import load_study

TASKS = ('neighbor', 'conflict')


def plot(out, means):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 800">',
           '<title>Who is speaking? Accuracy around the possible change of speaker</title>',
           '<rect width="100%" height="100%" fill="#faf9f4"/>',
           '<g font-family="sans-serif" font-size="15" fill="#183744">',
           '<text x="50" y="44" font-size="25">The Garden   /   G001-E     Who is speaking?</text>',
           '<text x="50" y="76">Mean accuracy (%)   ·   Turn 0 is the first possible message from a different speaker.</text>']
    styles = [('#b64a12','7 4'), ('#624d93','3 4'), ('#00665e','none')]
    for i, (color, dash) in enumerate(styles):
        x = 70+280*i
        svg.append(f'<path d="M{x} 113h52" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/>'
                   f'<text x="{x+62}" y="118">{ARMS[i]}</text>')
    for i, task in enumerate(TASKS):
        for j, event in enumerate(('same speaker', 'switch')):
            x, y = 74+510*j, 183+310*i
            svg.append(f'<text x="{x}" y="{y-17}" font-size="18">{task.title()} · {event}</text>'
                       f'<rect x="{x+140}" y="{y}" width="280" height="220" fill="#e8eeec"/>')
            for tick in range(5):
                top = y+220-55*tick
                svg.append(f'<path d="M{x} {top}h420" stroke="#a4b1b2" stroke-dasharray="2 3"/>'
                           f'<text x="{x-9}" y="{top+5}" text-anchor="end">{25*tick}</text>')
            for k, offset in enumerate(OFFSETS):
                svg.append(f'<text x="{x+35*k}" y="{y+242}" text-anchor="middle">{offset}</text>')
            for arm, (color, dash) in zip(ARMS, styles):
                points = ' '.join(f'{x+35*k},{y+220-220*v:.2f}' for k,v in enumerate(means[task][arm][j]))
                svg.append(f'<polyline points="{points}" stroke="{color}" stroke-width="3" '
                           f'stroke-dasharray="{dash}" fill="none"><title>{arm}</title></polyline>')
    svg.append('<text x="540" y="788" text-anchor="middle">Turns relative to boundary</text></g></svg>')
    (out/'switching.svg').write_text('\n'.join(svg), encoding='utf8')


def generate(seeds, pairs, out, steps=STEPS, count=EVAL):
    means, results = {}, {}
    with (out/'accuracy.csv').open('w', newline='') as f, (out/'training.csv').open('w', newline='') as g:
        scores, training = csv.writer(f), csv.writer(g)
        scores.writerow(['task','first','second','receiver','condition','offset','hits','trials'])
        training.writerow(['task','first','second','receiver','update','mean_reward'])
        for task in TASKS:
            data = {arm: [] for arm in ARMS}
            ceilings = []
            for i, seed in enumerate(seeds):
                print(task, seed, flush=True)
                other = (i+1) % len(seeds)
                first = pairs[i][0]
                second = pairs[other][0] if task == 'neighbor' else np.roll(first, 1, axis=0)
                label = seeds[other] if task == 'neighbor' else f'rotated-{seed}'
                senders = np.stack([first, second])
                ceilings.append((first+second).max(axis=0).sum()/8)
                for arm in ARMS:
                    state, history = learn(seed, arm, senders, steps)
                    key = (task, seed, label, arm)
                    training.writerows((*key, k, r) for k,r in enumerate(history, 1))
                    rates = evaluate(state, arm, senders, seed, count)
                    data[arm].append(rates)
                    for event, series in zip(('stay','switch'), rates):
                        scores.writerows((*key, event, t, round(rate*count), count)
                                         for t, rate in zip(OFFSETS, series))
            means[task] = {arm: np.mean(values, axis=0) for arm, values in data.items()}
            difference = np.asarray(data['memory'])[:,1,-4:].mean(axis=1) - np.asarray(
                data['blind'])[:,1,-4:].mean(axis=1)
            results[task] = dict(blind_ceiling=float(np.mean(ceilings)),
                                 late_difference=float(difference.mean()),
                                 memory_wins=int((difference > 0).sum()))
            for arm, (stay, switch) in means[task].items():
                results[task][arm] = dict(first=float(switch[4]), first_cost=float(stay[4]-switch[4]),
                                          late=float(switch[-4:].mean()),
                                          late_cost=float((stay-switch)[-4:].mean()))
    plot(out, means)
    return results


def field_note(results, n):
    c = results['conflict']
    a = results['neighbor']
    return f"""# The Garden · Field Note 07
## Who is speaking?

In the last experiment a receiver could hear a familiar mark and still have no way of knowing which patch it meant. This time I let one receiver see the speaker's identity. A second could remember its guesses and whether they worked. A third got only the current mark.

I played each conversation twice. The two versions began exactly alike. At a randomly chosen turn one version continued with the same speaker. In the other, somebody else took over without warning.

The toughest ambiguity was deliberate. I gave the second speaker the first speaker's buttons and moved every meaning one patch over. No single button could reveal who sent it.

On the first turn after that switch, the receiver with memory scored {c['memory']['first']:.1%}. That was a cost of {100*c['memory']['first_cost']:+.1f} percentage points relative to keeping the speaker. The receiver with a name tag scored {c['identity']['first']:.1%} after the switch.

![Matched conversations with and without a speaker change](switching.svg)

By turns five through eight after the change, counting the first changed message as turn zero, the memory receiver scored {c['memory']['late']:.1%}. The receiver using only the current mark scored {c['blind']['late']:.1%}. The difference was {100*c['late_difference']:+.1f} points, with memory ahead in {c['memory_wins']} of {n} comparisons. Against its own uninterrupted conversations the memory receiver still had a signed cost of {100*c['memory']['late_cost']:+.1f} points.

I also tried neighboring speakers from the original study. Here the marks themselves can give away the speaker. The late difference between memory and the current mark alone was {100*a['late_difference']:+.1f} points. The theoretical ceiling for the current mark alone averaged {a['blind_ceiling']:.1%} with neighbors and {c['blind_ceiling']:.1%} under forced conflict.

Both speakers were familiar by test time. Even a strong result could reflect a simple rule for reacting to a missed meal. How would these listeners fare with a stranger?

*Exploratory study. [Turn counts](accuracy.csv) · [Settings and estimates](summary.json) · [Training](training.csv). Draft prepared with ChatGPT.*
"""


def run(root, output):
    if output.exists():
        raise FileExistsError(output)
    seeds, pairs, meta = load_study(root)
    meta.update(study='G001-E v1', python=platform.python_version(), numpy=np.__version__,
                seeds=seeds, rng='PCG64', updates=STEPS, batch=BATCH, length=LENGTH,
                evaluation_pairs=EVAL, width=WIDTH, code_sha256={
                    m: hashlib.sha256(Path(__file__).with_name(m+'.py').read_bytes()).hexdigest()
                    for m in ('context_study','speakers','signaling','transfer','report')})
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        out = Path(tmp)/'study'
        out.mkdir()
        meta['results'] = generate(seeds, pairs, out)
        (out/'summary.json').write_text(json.dumps(meta, indent=2, allow_nan=False)+'\n')
        (out/'field-note-07.md').write_text(field_note(meta['results'], len(seeds)), encoding='utf8')
        out.rename(output)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path('artifacts/G001'))
    parser.add_argument('--output', type=Path, default=Path('runs/G001-E'))
    args = parser.parse_args()
    run(args.source, args.output)
