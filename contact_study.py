"""G001-G runner and Field Note 09."""
import argparse
import csv
import hashlib
import json
import platform
import tempfile
from contextlib import ExitStack
from pathlib import Path

import numpy as np

from stranger import (BATCH, DRIFT, EPISODES, LENGTH, SEEDS, STEPS, design, evaluate, fit)


def contrasts(scores):
    def diff(task, left, right, window, level=-1):
        return float(scores[task, level, left][window].mean() -
                     scores[task, level, right][window].mean())

    result = dict(familiar_early=diff('familiar', 'meta', 'fixed', slice(0, 8)),
                  stranger_early=diff('stranger', 'meta', 'fixed', slice(0, 8)),
                  stranger_late=diff('stranger', 'meta', 'fixed', slice(-8, None)))
    result['adaptation'] = result['stranger_late'] - result['stranger_early']
    for level in DRIFT:
        for window, turns in [('early', slice(0, 8)), ('late', slice(-8, None))]:
            result[f'recall_{level}_{window}'] = diff('return', 'recall', 'reset', turns, level)
    return result


def plot(means, out):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 520">',
           '<title>First contact and the effect of replaying a past encounter</title>',
           '<rect width="100%" height="100%" fill="#faf9f4"/>',
           '<g font-family="sans-serif" font-size="15" fill="#183744">',
           '<text x="52" y="44" font-size="26">The Garden   /   G001-G     The stranger</text>',
           '<text x="52" y="81">First encounter · new speaker</text>',
           '<text x="570" y="81">Reunion · first eight turns</text>']
    styles = [('#146a64','none'), ('#af491d','7 4'), ('#504187','3 4')]
    for panel in range(2):
        x = 72 + 516*panel
        for tick in range(5):
            y = 386-60*tick
            svg.append(f'<path d="M{x} {y}h414" stroke="#abb7b9" stroke-dasharray="2 3"/>'
                       f'<text x="{x-10}" y="{y+5}" text-anchor="end">{25*tick}%</text>')
        arms = ('meta','fixed','bayes') if not panel else ('recall','reset','wrong')
        labels = ('Varied','Fixed','Bayesian') if not panel else ('Replay','Reset','Wrong record')
        axis = 'Message number' if not panel else 'Button meanings changed'
        ticks = range(1, LENGTH+1) if not panel else DRIFT
        for k, t in enumerate(ticks):
            if panel or t == 1 or t%4 == 0:
                svg.append(f'<text x="{x+414*k/(len(ticks)-1)}" y="413" text-anchor="middle">{t}</text>')
        svg.append(f'<text x="{x+207}" y="453" text-anchor="middle">{axis}</text>')
        for j, (arm, label) in enumerate(zip(arms, labels)):
            color, dash = styles[j]
            values = ([means['return', d, arm][:8].mean() for d in DRIFT] if panel
                      else means['stranger', -1, arm])
            points = ' '.join(f'{x+414*k/(len(values)-1):.2f},{386-240*v:.2f}'
                              for k, v in enumerate(values))
            key = x+134*j
            svg.append(f'<g stroke="{color}" stroke-width="3" stroke-dasharray="{dash}" fill="none">'
                       f'<polyline points="{points}"/><path d="M{key} 111h30"/></g>'
                       f'<text x="{key+37}" y="116">{label}</text>')
    svg.append('<text x="52" y="496">True accuracy averaged across seeds. Random guessing gives 25%. Lines join tested values.</text></g></svg>')
    (out/'contact.svg').write_text('\n'.join(svg), encoding='utf8')


def article(means, effects):
    def pct(key, window):
        return f'{means[key][window].mean():.1%}'

    rows = []
    for task in ('familiar','stranger'):
        for arm in ('fixed','meta','bayes'):
            key = task, -1, arm
            rows.append(f'| {task} | {arm} | {pct(key, slice(8))} | {pct(key, slice(-8,None))} |')
    table = '\n'.join(rows)
    drift = []
    for d in DRIFT:
        values = ' | '.join(pct(('return', d, arm), slice(8)) for arm in ('recall','reset','wrong','carry'))
        drift.append(f"| {d} | {values} | {effects[f'recall_{d}_early']*100:+.2f} |")
    reunion = '\n'.join(drift)
    return f"""# The Garden · Field Note 09
## The stranger

One listener spent its entire education with four speakers. Its twin spent half that time with the same four and the rest meeting strangers. They started with identical weights. They had exactly the same number of chances to eat.

I wanted to know what that education bought them when a stranger pressed a button for the first time. Both could remember what happened after a guess. Neither could change its weights during the test.

| Speaker | Listener | First eight turns | Last eight turns |
|---|---|---:|---:|
{table}

Among familiar speakers the varied listener (meta) scored {100*effects['familiar_early']:+.2f} percentage points relative to its twin in the opening eight turns. With strangers, the gap went from {100*effects['stranger_early']:+.2f} points in the opening eight turns to {100*effects['stranger_late']:+.2f} in the closing eight. The Bayesian reference knew the rules for constructing a dictionary and had to discover its contents.

![First contact and reunion](contact.svg)

### A face from the past

After three intervening conversations, I brought back the stranger. I gave one copy of the varied listener a record of their first meeting. A second started fresh. A third got somebody else's record. The fourth carried on thinking about everything that had happened in between.

I also changed the meanings of some buttons while the speaker was away. Each row shows the first eight turns of a separate reunion. The last column measures the value of remembering in percentage points.

| Changed out of eight | Replay | Reset | Wrong record | Carry on | Replay minus reset |
|---:|---:|---:|---:|---:|---:|
{reunion}

With no change, replay made a difference of {100*effects['recall_0_early']:+.2f} points. When every meaning changed, that difference was {100*effects['recall_8_early']:+.2f} points. By the last eight turns of that complete change it was {100*effects['recall_8_late']:+.2f} points.

I handed the listener the record myself. Whether it could recognize a returning speaker and decide when to trust a memory remains open.

*Exploratory study. [Design](../../Contact.md) · [Per-seed effects](effects.csv) · [Turn counts](accuracy.csv) · [Settings](summary.json). Draft prepared with ChatGPT.*
"""


def generate(out, seeds=SEEDS, count=EPISODES, steps=STEPS):
    totals, effects, plan = {}, [], []
    with ExitStack() as stack:
        def writer(name, header):
            f = stack.enter_context((out/name).open('w', newline=''))
            w = csv.writer(f)
            w.writerow(header.split())
            return w
        accuracy = writer('accuracy.csv', 'seed task changed arm turn hits trials')
        training = writer('training.csv', 'seed arm update hits trials')
        individual = writer('episodes.csv', 'seed episode task changed arm hits_by_turn')
        for seed in seeds:
            print('G001-G', seed, flush=True)
            paths, visitors, ids = design(seed, count)
            plan.append(dict(seed=seed, familiar=ids[:4].tolist(), paths=paths.tolist(),
                             interludes=visitors.tolist()))
            models, history = fit(seed, ids, steps)
            training.writerows(history)
            scores = evaluate(seed, paths, visitors, ids, models)
            effects.append(contrasts(scores))
            for key, hit in scores.items():
                if hit.shape != (LENGTH, count):
                    raise ValueError(key)
                totals[key] = totals.get(key, 0) + hit.mean(axis=1)
                accuracy.writerows((seed, *key, t, n, count) for t,n in enumerate(hit.sum(axis=1), 1))
                for i, row in enumerate(hit.T):
                    individual.writerow((seed, i, *key, ''.join('1' if x else '0' for x in row)))
        paired = writer('effects.csv', 'seed '+' '.join(effects[0]))
        paired.writerows((s, *e.values()) for s, e in zip(seeds, effects))

    means = {k: v/len(seeds) for k,v in totals.items()}
    average = {k: float(np.mean([e[k] for e in effects])) for k in effects[0]}
    metadata = dict(study='G001-G v1', seeds=list(seeds), episodes=count, updates=steps, batch=BATCH,
                    length=LENGTH, rng='PCG64', python=platform.python_version(), numpy=np.__version__,
                    paired_mean=average, design=plan,
                    code_sha256={m: hashlib.sha256(Path(__file__).with_name(m+'.py').read_bytes()).hexdigest()
                                 for m in ('stranger','contact_study','unreliable','speakers','signaling')})
    (out/'summary.json').write_text(json.dumps(metadata, allow_nan=False, indent=2)+'\n')
    plot(means, out)
    (out/'field-note-09.md').write_text(article(means, average), encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('runs/G001-G'))
    args = parser.parse_args()
    if args.output.exists():
        parser.error('Choose a fresh directory')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        out = Path(tmp)/'study'
        out.mkdir()
        generate(out)
        out.rename(args.output)
