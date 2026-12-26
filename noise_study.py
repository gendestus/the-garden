"""G001-F release builder. Keep real and reported outcomes separate."""
import argparse
import csv
import hashlib
import json
import platform
import tempfile
from contextlib import ExitStack
from pathlib import Path

import numpy as np

from unreliable import (BATCH, EVAL, LENGTH, LIMITS, NOISE, OVERLAP, REGIMES, STEPS,
                        bayes, draws, network, rng, roster, thresholds, train, vocabulary)


def probe(path, speakers, size):
    """Nearest-centroid readout of current speaker after feedback, held out by episode."""
    h = np.stack([row[3] for row in path])
    split = h.shape[1]//2
    x, y = h[:, :split], speakers[:, :split]
    if any(not (y == j).any() for j in range(size)):
        return None
    centers = np.stack([x[y == j].mean(0) for j in range(size)])
    test = h[:, split:]
    closest = (2*test @ centers.T - (centers**2).sum(1)).argmax(2)
    return float((closest == speakers[:, split:]).mean())


def process(writers, seed, size, level, familiar, maps, states, count):
    scores, behavior, traces = writers
    for r, regime in enumerate(REGIMES):
        for n, noise in enumerate(NOISE):
            # Noise masks are nested. All learners share the same underlying conversations.
            batch = draws(rng(seed, 3, r), size, count, r, noise)
            active, marks, flips = batch[:3]
            change = active[1:] != active[:-1]
            key = (seed, size, level, familiar, regime, noise)
            outcomes = dict(zip([f'wait_{limit}' for limit in LIMITS], thresholds(maps, batch)))
            outcomes['bayes'] = bayes(maps, batch, regime, noise)
            for arm, state in states.items():
                hit, _, path = network(state, arm, maps, batch, trace=True)
                outcomes[arm] = hit
                revised = np.stack([p[0] != p[2] for p in path])
                correct = hit & ~flips
                false_negative = hit & flips
                real_miss = ~hit & ~flips
                fields = [(int((revised & mask).sum()), int(mask.sum()))
                          for mask in (correct, false_negative, real_miss)]
                behavior.writerow([*key, arm, *sum(fields, ()), probe(path, active, size)])
                if regime == 'single' and noise == .15:
                    for t, (action, reward, new, hidden) in enumerate(path):
                        traces.writerow([*key, arm, 0, t, active[t,0], marks[t,0], action[0],
                                         int(hit[t,0]), reward[0], new[0], json.dumps(hidden[0].tolist())])
            for arm, hit in outcomes.items():
                scores.writerow([*key, arm, int(hit.sum()), hit.size,
                                 int(hit[1:][change].sum()), int(change.sum())])


def analyze(out, roster_name):
    with (out/'accuracy.csv').open() as f:
        rows = list(csv.DictReader(f))
    with (out/'behavior.csv').open() as f:
        behavior = list(csv.DictReader(f))
    summary = []
    for regime in REGIMES:
        for noise in NOISE:
            def selected(row):
                return row['regime'] == regime and float(row['noise']) == noise and row['roster'] == roster_name
            totals = {}
            for row in filter(selected, rows):
                hits, trials = totals.get(row['arm'], (0,0))
                totals[row['arm']] = hits+int(row['hits']), trials+int(row['trials'])
            accuracy = {k: h/t for k,(h,t) in totals.items()}
            strategies = [k for k in accuracy if k.startswith('wait_')]
            best = max(accuracy[k] for k in strategies)
            best_limits = [k for k in strategies if accuracy[k] == best]
            sensitivity = {}
            for arm in ('memory','gru'):
                group = [r for r in filter(selected, behavior) if r['arm'] == arm]
                for kind in ('positive','false_negative'):
                    total = sum(int(r[kind+'_n']) for r in group)
                    sensitivity[arm+'_'+kind] = (sum(int(r[kind+'_revised']) for r in group)/total
                                                if total else None)
            summary.append(dict(regime=regime, noise=noise, accuracy=accuracy,
                                best_limits=best_limits, revision=sensitivity))
    return summary


def patience_contrast(summary):
    benefits = {cell['regime']: cell['accuracy']['wait_2'] - cell['accuracy']['wait_1']
                for cell in summary if cell['noise'] == .15}
    return benefits['none'] - benefits['repeated']


def article(summary, novel):
    rows = []
    for cell in summary:
        scores = cell['accuracy']
        winners = ', '.join('never' if x == 'wait_25' else x[5:] for x in cell['best_limits'])
        rows.append(f"| {cell['regime']} | {cell['noise']:.0%} | {winners} | "
                    f"{scores['wait_1']:.1%} | {scores[cell['best_limits'][0]]:.1%} | "
                    f"{scores['memory']:.1%} | {scores['gru']:.1%} | {scores['bayes']:.1%} |")
    table = '\n'.join(rows)
    example = next(x for x in summary if x['regime']=='single' and x['noise']==.15)
    rates = example['revision']
    stranger = next(x for x in novel if x['regime']=='single' and x['noise']==.15)
    return f"""# The Garden · Field Note 08
## The unreliable narrator

A listener picked the right patch. It got a message saying it had missed. Should it change its mind?

Until now, the feedback in these conversations had been honest. This time I flipped some of the answers. I kept a separate score of the meals actually found.

One listener moved to the next possible speaker after a single reported failure. Another waited for two consecutive failures. I tried several patience settings, including one that never changed its initial guess. I also trained two listeners that could learn their own response to a missed meal.

### When did waiting pay?

These are true scores with familiar speakers. The wait column gives the best consecutive-miss threshold among the rules I tried. I picked it after seeing the scores. The rules and Bayesian listener received the dictionaries. The two neural listeners had to learn them.

| Switch pattern | Flipped | Wait | One miss | Best rule | Memory | Gated | Bayesian |
|---|---:|---:|---:|---:|---:|---:|---:|
{table}

![True meal accuracy by patience threshold](patience.svg)

With 15% of answers flipped, I measured how much accuracy changed when a listener waited for two misses instead of one. Subtracting the change in conversations with repeated speaker changes from the change in stable ones gave {100*patience_contrast(summary):+.2f} percentage points. A positive difference favors greater patience in stable settings.

### The instant after a lie

In conversations with one switch and 15% unreliable feedback, I asked what the gated listener would choose if the same button appeared again immediately. After a correct answer that was falsely marked wrong it changed its choice {rates['gru_false_negative']:.1%} of the time. After a correctly reported success the figure was {rates['gru_positive']:.1%}. The hypothetical choice never affected the next turn.

This measures a change of answer. It cannot establish that the listener decided a different speaker had taken over. The hidden-state readout asks a separate question about whether speaker information was available.

### An unfamiliar room

I replayed that same condition with speakers whose dictionaries the neural listeners had never practiced. The gated listener went from {example['accuracy']['gru']:.1%} with familiar speakers to {stranger['accuracy']['gru']:.1%} with the newcomers. Blind guessing averages 25%. The rule-based listeners still had access to the correct dictionaries, so they had an advantage here.

*Exploratory synthetic conversations. [Scores including strangers](accuracy.csv) · [Revisions and readout](behavior.csv) · [Selected trajectories](trajectories.csv) · [Settings](summary.json). Draft prepared with ChatGPT.*
"""


def chart(summary, out):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 610">',
           '<title>True accuracy by consecutive reported misses before switching</title>',
           '<rect width="100%" height="100%" fill="#faf9f4"/>',
           '<g fill="#16313b" font-family="sans-serif" font-size="15">',
           '<text x="42" y="46" font-size="25">G001-F   /   How long should a listener wait?</text>',
           '<text x="42" y="79">True accuracy (%) with familiar speakers · darker cells mean more meals found</text>',
           '<text x="44" y="122">Changes</text><text x="200" y="122">Noise</text>']
    for j, limit in enumerate(LIMITS):
        title = 'Never' if limit == 25 else str(limit)
        svg.append(f'<text x="{325+j*107}" y="122" text-anchor="middle">{title}</text>')
    for i, cell in enumerate(summary):
        y = 136+33*i+10*(i//4)
        if i%4 == 0:
            svg.append(f'<text x="44" y="{y+21}">{cell["regime"].title()}</text>')
        svg.append(f'<text x="205" y="{y+21}">{cell["noise"]:.0%}</text>')
        for j, limit in enumerate(LIMITS):
            key = f'wait_{limit}'
            v = cell['accuracy'][key]
            color = '#' + ''.join(f'{round(244*(1-v)+v*c):02x}' for c in (1,75,82))
            ink = 'white' if v > .61 else '#102228'
            stroke = '#d27013' if key in cell['best_limits'] else 'none'
            x = 274+j*107
            svg.append(f'<rect x="{x}" y="{y}" width="102" height="30" fill="{color}" stroke="{stroke}" stroke-width="2"/>'
                       f'<text x="{x+51}" y="{y+21}" text-anchor="middle" fill="{ink}">{v*100:.2f}</text>')
    svg.append('<text x="42" y="588">Columns show consecutive misses before switching. Orange outlines mark row maxima before rounding.</text></g></svg>')
    (out/'patience.svg').write_text('\n'.join(svg), encoding='utf8')


def generate(out, replicates=3, steps=STEPS, count=EVAL, sizes=(2,4,8)):
    common = 'seed size overlap roster regime noise arm '
    headers = {
        'accuracy': common+'hits trials change_hits changes',
        'behavior': common+'positive_revised positive_n false_negative_revised false_negative_n '
                    'miss_revised miss_n speaker_readout',
        'trajectories': common+'episode turn speaker mark action hit feedback revised_choice state_json',
    }
    rosters = []
    with ExitStack() as stack:
        writers = []
        for name, header in headers.items():
            writer = csv.writer(stack.enter_context((out/(name+'.csv')).open('w', newline='')))
            writer.writerow(header.split())
            writers.append(writer)
        for size in sizes:
            for i, (level, target) in enumerate(OVERLAP.items()):
                for rep in range(replicates):
                    seed = 60000+1000*size+100*i+rep
                    print('G001-F', size, level, seed, flush=True)
                    ids, score = roster(rng(seed, 4), size, target)
                    unseen, other = roster(rng(seed, 5), size, target, ids)
                    rosters.append(dict(seed=seed, familiar=ids.tolist(), novel=unseen.tolist(),
                                        agreement=score, novel_agreement=other))
                    maps = vocabulary()[ids]
                    states = {arm: train(seed, maps, arm, steps) for arm in ('memory','gru')}
                    for label, codes in [('familiar', maps), ('novel', vocabulary()[unseen])]:
                        process(writers, seed, size, level, label, codes, states, count)
    summary = analyze(out, 'familiar')
    novel = analyze(out, 'novel')
    chart(summary, out)
    meta = dict(stable_minus_repeated_15=patience_contrast(summary), study='G001-F v1', rosters=rosters, python=platform.python_version(),
                numpy=np.__version__, steps=steps, batch=BATCH, turns=LENGTH, episodes=count,
                limits=LIMITS, rng='PCG64', familiar_summary=summary, novel_summary=novel,
                code_sha256={name: hashlib.sha256(Path(__file__).with_name(name+'.py').read_bytes()).hexdigest()
                             for name in ('noise_study','unreliable','speakers','signaling')})
    (out/'summary.json').write_text(json.dumps(meta, indent=2, allow_nan=False)+'\n')
    (out/'field-note-08.md').write_text(article(summary, novel), encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('runs/G001-F'))
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose an unused output directory')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        out = Path(tmp)/'bundle'
        out.mkdir()
        generate(out)
        out.rename(args.output)
