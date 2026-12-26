"""G002 exploratory pilot. Run from a checkout with NumPy installed."""
import argparse
import csv
import hashlib
import io
import json
import platform
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from island import CHANNELS, N, TICKS
from island_replay import capture, render
from island_policy import episode, learn

SEEDS = (2101, 2102, 2103, 2104)
UPDATES, BATCH, EVAL = 96, 8, 24


def provenance():
    return dict(numpy=np.__version__, python=platform.python_version(), rng='PCG64',
                hashes={name: hashlib.sha256(Path(__file__).with_name(name+'.py').read_bytes()).hexdigest()
                        for name in ('island', 'island_policy', 'island_study', 'signaling')})


def worker(job):
    seed, channel, updates, batch, cache = job
    if cache is not None:
        path = cache/f'{seed}-{channel}.npz'
        if path.exists():
            with np.load(path, allow_pickle=False) as data:
                return data['weights'], str(data['history'])
    print('Training', seed, channel, flush=True)
    history = io.StringIO()
    weights = learn(seed, channel, updates, batch, csv.writer(history))
    if cache is not None:
        tmp = path.with_suffix('.tmp.npz')
        np.savez(tmp, weights=weights, history=history.getvalue())
        tmp.replace(path)
    return weights, history.getvalue()


def evaluate(seed, arm, weights, count, records=None):
    tests = [('normal',arm,False)]
    if arm in ('vocal','free'):
        tests += [('shuffle','free_shuffle' if arm == 'free' else 'scrambled',False), ('mute','free_cut' if arm == 'free' else 'cut',False)]
    if arm == 'silent':
        tests.append(('hide_neighbors',arm,True))
    results = []
    for label, channel, hide in tests:
        frames = []
        def trace(tick, world, actions, marks):
            capture(frames, tick, world, actions, marks)
        w, _ = episode(count, seed, 2, 0, channel, weights, hide=hide,
                       trace=trace if records is not None else None)
        if records is not None:
            capture(frames, w.tick, w, np.full_like(w.energy, -1), np.zeros_like(w.energy))
            records[arm+' / '+label] = frames
            records['sites'] = w.sites[0].tolist()
        for i in range(count):
            row = dict(seed=seed, island=i, arm=arm, test=label,
                       live_ticks=int(w.lifetime[i].sum()), survivors=int((w.energy[i]>0).sum()))
            row.update({k:int(v[i]) for k,v in w.stats.items()})
            row.update({f'mark_{j+1}':int(x) for j,x in enumerate(w.symbols[i])})
            results.append(row)
    return results


def evaluate_job(job):
    records = {} if job[-1] else None
    return evaluate(*job[:-1], records), records


def summarize(rows, seeds):
    summary = {}
    for arm, test in dict.fromkeys((r['arm'],r['test']) for r in rows):
        group = [r for r in rows if r['arm']==arm and r['test']==test]
        def total(key):
            return sum(r[key] for r in group)
        values = [float(np.mean([r['live_ticks'] for r in group if r['seed']==seed])/(N*TICKS))
                  for seed in seeds]
        summary[arm+'_'+test] = dict(live_fraction=float(np.mean(values)), by_seed=values,
            extinction=sum(r['survivors']==0 for r in group)/len(group),
            meals=total('meals')/len(group), speech=total('emitted')/total('decisions'),
            delivered=total('delivered'), altered=total('altered'),
            adjacency=total('adjacent')/total('decisions'))
    return summary


def contrast(summary, a, b):
    x, y = [np.array(summary[key]['by_seed']) for key in (a,b)]
    return dict(mean_pp=float(100*(x-y).mean()), paired_pp=(100*(x-y)).tolist())


def figure(summary, out):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 540">',
           '<title>G002 · Average share of possible survival time</title>',
           '<rect width="100%" height="100%" fill="#faf9f4"/>',
           '<g fill="#16313b" font-family="sans-serif" font-size="16">',
           '<text x="40" y="48" font-size="25">The Island   /   How long did the inhabitants live?</text>',
           '<text x="40" y="81">Share of 512 ticks survived · Bars show means, circles show individual seeds</text>']
    for i, arm in enumerate(('random','forager',*CHANNELS)):
        y=110+i*52
        data = summary[arm+'_normal']
        value = data['live_fraction']
        color = '#875235' if i<2 else '#11696b'
        svg.append(f'<text x="40" y="{y+21}">{arm.title()}</text>'
                   f'<rect x="177" y="{y}" width="600" height="31" fill="#e0e6e2"/>'
                   f'<rect x="177" y="{y}" width="{600*value}" height="31" fill="{color}"/>'
                   f'<text x="809" y="{y+21}">{value:.2%}</text>')
        for j, score in enumerate(data['by_seed']):
            svg.append(f'<circle cx="{177+600*score}" cy="{y+5+7*j}" r="3.5" stroke="#153136" fill="#fff"/>')
    svg.append('<text x="40" y="507">Brown indicates scripted controls. Full width represents every inhabitant alive for all 512 ticks.</text></g></svg>')
    (out/'survival.svg').write_text('\n'.join(svg), encoding='utf8')


def note(summary, comparisons):
    lines = []
    for name in ('random','forager',*CHANNELS):
        r = summary[name+'_normal']
        lines.append(f"| {name} | {r['live_fraction']:.2%} | {r['meals']:.1f} | {r['speech']:.2%} | {r['extinction']:.1%} |")
    table = '\n'.join(lines)
    def effect(name):
        return f"{comparisons[name]['mean_pp']:+.2f}"

    checks = []
    for arm in ('vocal','free'):
        r = summary[arm+'_shuffle']
        checks.append(f"| {arm} | {effect(arm+'_shuffle')} | {effect(arm+'_mute')} | {r['altered']:,} / {r['delivered']:,} |")
    interventions = '\n'.join(checks)
    return f"""# The Garden · Field Note 10
## The first island

In the first phase, someone always pressed a button. On this island I gave the inhabitants a ninth choice. They could say nothing.

Sixteen inhabitants start with 64 units of energy each. There are twelve places to eat. An inhabitant can see only two squares in each direction. Pressing a button usually costs as much as living another turn. The nearest listener might be a competitor for the very meal that keeps the speaker alive.

I first sent out a random walker and a simple forager that heads toward visible food. Then I trained five populations on the same sequence of landscapes. Each learner earned credit for its own time alive.

[Open the first island replay](replay.html) by saving the HTML file and opening it in a browser.

![Survival across the seven populations](survival.svg)

| Population | Time survived | Meals per island | Turns speaking | Islands empty at the end |
|---|---:|---:|---:|---:|
{table}

The silent population had no voice. Vocal paid to speak. Scrambled paid too, but the buttons were shuffled among speakers on each turn. Free could speak without spending energy. Cut paid for messages nobody heard.

### Did anyone listen?

I froze the trained policies and replayed the islands. In one version, I shuffled the marks. In another, I silenced delivery while preserving the cost of sending. Positive numbers mean the intact channel bought more survival time, in percentage points.

| Listener population | Intact minus shuffled | Intact minus muted | Deliveries changed by shuffling |
|---|---:|---:|---:|
{interventions}

A lone speaker has nobody to swap marks with. When few deliveries changed, the shuffle tells us little. Muting also removes information carried by timing.

### What could they learn by watching?

I hid other bodies from the silent population while leaving collisions in place. Visible neighbors changed survival by {effect('visibility')} percentage points. This tests the use of occupancy information. It cannot distinguish avoidance from attraction or establish intent.

This is a pilot. Shared weights can make inhabitants act alike, and even a random policy speaks sometimes. Before calling any behavior communication, I want to see whether changing what arrives reliably changes what listeners do.

[Paired outcomes](islands.csv) · [Study design](../../Island-Pilot.md) · [Summary](summary.json). Draft prepared with ChatGPT.
"""


def generate(out, seeds=SEEDS, updates=UPDATES, batch=BATCH, count=EVAL, workers=1, cache=None):
    meta = dict(study='G002 pilot v1', seeds=seeds, updates=updates, batch=batch,
                evaluation_islands=count, **provenance())
    if cache:
        cache = cache/hashlib.sha256(json.dumps(meta, sort_keys=True).encode()).hexdigest()
        cache.mkdir(parents=True, exist_ok=True)
    rows = []
    replay = {}
    for seed in seeds:
        for arm in ('random','forager'):
            rows.extend(evaluate(seed, arm, None, count, replay if seed == seeds[0] else None))
    control = summarize(rows, seeds)
    if control['forager_normal']['live_fraction'] <= control['random_normal']['live_fraction']:
        raise ValueError('Inspect controls before training. Forager did not beat random.')
    jobs = [(seed, arm, updates, batch, cache) for seed in seeds for arm in CHANNELS]
    weights = {}
    with ProcessPoolExecutor(max_workers=workers) as pool, (out/'training.csv').open('w',newline='') as f:
        csv.writer(f).writerow('seed arm update live_fraction meals emitted decisions'.split())
        for (seed, arm, *_), (params, history) in zip(jobs,pool.map(worker,jobs)):
            weights[seed,arm] = params
            f.write(history)
        print('Frozen comparisons', flush=True)
        for result, record in pool.map(evaluate_job, [(s,a,w,count,s == seeds[0]) for (s,a),w in weights.items()]):
            rows.extend(result)
            if record:
                replay.update(record)
    render(out, seeds[0], replay.pop("sites"), replay)
    with (out/'islands.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    summary = summarize(rows, seeds)
    comparisons = {arm+'_'+test:contrast(summary,arm+'_normal',arm+'_'+test)
                   for arm in ('vocal','free') for test in ('shuffle','mute')}
    comparisons['visibility'] = contrast(summary,'silent_normal','silent_hide_neighbors')
    comparisons['paid_delivery'] = contrast(summary,'vocal_normal','cut_normal')
    meta.update(outcomes=summary, comparisons=comparisons)
    (out/'summary.json').write_text(json.dumps(meta,indent=2,allow_nan=False)+'\n')
    (out/'policies.json').write_text(json.dumps({f'{s}-{a}':w.tolist() for (s,a),w in weights.items()},
                                                allow_nan=False)+'\n')
    figure(summary,out)
    (out/'field-note-10.md').write_text(note(summary,comparisons), encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('runs/G002-pilot'))
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    if args.output.exists() or args.workers < 1:
        parser.error('Choose a new destination and at least one worker')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        out = Path(tmp)/'bundle'
        out.mkdir()
        generate(out,workers=args.workers,cache=Path('runs/G002-cache'))
        out.rename(args.output)
