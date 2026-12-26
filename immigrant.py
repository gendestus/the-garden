"""G001-D. Adapt a receiver while keeping the resident sender fixed."""
import csv
import hashlib

import numpy as np

from signaling import BATCH, apply_adam, gradients, initialize, policy, receive, rng, sample

UPDATES = 1024
WINDOW = 16


def newcomer(seed, path, pair):
    state = initialize(seed)
    with np.load(path, allow_pickle=False) as data:
        if data['seed'].item() != seed or data['step'].item() != 1024:
            raise ValueError(f'Wrong seed or checkpoint at {path}')
        for suffix in 'wbvc':
            key = 'receiver' + suffix
            value = data[key]
            if value.shape != state[key].shape or value.dtype != np.float32 or not np.isfinite(value).all():
                raise ValueError(f'Invalid {key} at {path}')
            state[key] = value
    np.testing.assert_allclose(policy(state, 'receiver')[1], pair[1], rtol=0, atol=1e-6)
    return state


def adapt(state, host, home, split, updates=UPDATES):
    """Evaluate exact local and original performance at step zero and after each update."""
    scores = np.empty((updates+1, 2))
    for step in range(updates+1):
        p = policy(state, 'receiver')[1].astype(float)
        p /= p.sum(axis=1, keepdims=True)
        scores[step] = np.trace(host @ p)/4, np.trace(home @ p)/4
        if step == updates:
            break

        def stream(name):
            return rng(state['seed'], split, step, name)

        target = stream('target').integers(4, size=BATCH)
        marks = sample(host, target, stream('emit').random(BATCH))
        forward, choice, reward = receive(state, target, marks, stream('choose').random(BATCH))
        advantage = reward - state['baseline']
        grads, _ = gradients(state['receiverv'], forward, marks, choice, advantage)
        apply_adam(state, 'receiver', grads, step+1)
        state.update(step=step+1, baseline=.95*state['baseline'] + .05*float(reward.mean()))
    if not np.isfinite(scores).all():
        raise ValueError('Non-finite performance')
    return scores


def sustained(local):
    windows = np.lib.stride_tricks.sliding_window_view(local, WINDOW)
    starts = np.flatnonzero((windows >= .9).all(axis=1))
    return int(starts[0]) if starts.size else None


def draw_curves(series, out):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 540">',
           '<title>G001-D · Mean expected accuracy by training update</title>',
           '<rect width="100%" height="100%" fill="#faf9f4"/>',
           '<g font-family="sans-serif" fill="#183744">',
           '<text x="48" y="44" font-size="24">The Garden   /   G001-D     The immigrant</text>',
           '<text x="48" y="76">Mean expected accuracy (%) across visitors   ·   Dotted grid at 25% intervals</text>']
    styles = [('trained local', '#00665e', 'none'), ('fresh local', '#b64a12', '8 4'),
              ('trained home', '#624d93', '3 4')]
    for k, (name, color, dash) in enumerate(styles):
        x = 70 + k*268
        svg.append(f'<path d="M{x} 111h52" stroke="{color}" stroke-width="3" stroke-dasharray="{dash}"/>'
                   f'<text x="{x+62}" y="116">{name}</text>')
    for index, (task, title) in enumerate([('neighbor', 'New partner'), ('conflict', 'Forced conflict')]):
        x = 80 + index*500
        svg.append(f'<text x="{x}" y="163" font-size="19">{title}</text>')
        for tick in range(5):
            y = 454-65*tick
            svg.append(f'<path d="M{x} {y}h410" stroke="#9daeb3" stroke-dasharray="2 3"/>'
                       f'<text x="{x-9}" y="{y+5}" text-anchor="end">{25*tick}</text>'
                       f'<text x="{x+102.5*tick}" y="481" text-anchor="middle">{UPDATES*tick//4}</text>')
        for (name, color, dash), values in zip(styles, series[task]):
            points = ' '.join(f'{x+i*410/UPDATES:.2f},{454-v*260:.2f}' for i,v in enumerate(values))
            svg.append(f'<polyline points="{points}" stroke="{color}" stroke-dasharray="{dash}" '
                       f'stroke-width="2.5" fill="none"><title>{name}</title></polyline>')
    svg.append('<text x="520" y="519" text-anchor="middle">Training updates</text></g></svg>')
    (out/'learning.svg').write_text('\n'.join(svg), encoding='utf8')


def generate(root, seeds, pairs, out):
    paths = [root/'populations'/str(s)/'connected/step-1024.npz' for s in seeds]
    trained = [newcomer(s, path, pair) for s, path, pair in zip(seeds, paths, pairs)]
    results, series = {}, {}
    with (out/'curves.csv').open('w', newline='') as f, (out/'receivers.csv').open('w', newline='') as g:
        curves, report = csv.writer(f), csv.writer(g)
        curves.writerow(['task','resident','visitor','history','update','local','home'])
        report.writerow(['task','resident','visitor','history','local_start','local_end',
                         'local_mean_0_1023','first_sustained_90','home_start','home_end',
                         'home_loss','joint_ceiling'])
        for task, split in [('neighbor', 5), ('conflict', 6)]:
            outcomes = []
            series[task] = np.zeros((3, UPDATES+1))
            for i, resident in enumerate(seeds):
                j = (i+1) % len(seeds)
                visitor = seeds[j]
                home = pairs[j][0]
                host = pairs[i][0] if task == 'neighbor' else np.roll(home, 1, axis=0)
                # Best equal-mixture score attainable without sender identity.
                ceiling = (home+host).max(axis=0).sum()/8
                label = resident if task == 'neighbor' else f'rotated-{visitor}'
                row = []
                for history, state in [('trained', trained[j]), ('fresh', initialize(visitor))]:
                    # Copy parameters and optimizer buffers before either task can mutate them.
                    state = {k: v.copy() if isinstance(v, np.ndarray) else v for k, v in state.items()}
                    scores = adapt(state, host, home, split, UPDATES)
                    local, original = scores.T
                    if history == 'trained':
                        series[task][0] += local/len(seeds)
                        series[task][2] += original/len(seeds)
                    else:
                        series[task][1] += local/len(seeds)
                    key = (task, label, visitor, history)
                    curves.writerows((*key, t, *values) for t, values in enumerate(scores))
                    mean = local[:-1].mean()
                    first = sustained(local)
                    loss = original[0]-original[-1]
                    report.writerow([*key, local[0], local[-1], mean, first, original[0],
                                     original[-1], loss, ceiling])
                    row.extend([mean, first is not None, local[-1], loss, ceiling])
                outcomes.append(row)
            values = np.array(outcomes)
            delta = values[:,0]-values[:,5]
            results[task] = dict(mean_advantage=float(delta.mean()), trained_wins=int((delta>0).sum()),
                                 trained_reached=int(values[:,1].sum()), fresh_reached=int(values[:,6].sum()),
                                 trained_final=float(values[:,2].mean()), fresh_final=float(values[:,7].mean()),
                                 home_loss=float(values[:,3].mean()), joint_ceiling=float(values[:,4].mean()))
    draw_curves(series, out)
    n, c = results['neighbor'], results['conflict']
    note = f"""# The Garden · Field Note 06
## The immigrant

I sent each of 24 receivers to a new partner. Alongside each visitor went a copy of its younger self, exactly as it was initialized before its first lesson. The local sender never changed. Both visitors saw the same marks and got the same number of chances to learn.

Over {UPDATES:,} batches, prior training made a difference of {100*n['mean_advantage']:+.2f} percentage points in average expected local accuracy (trained minus fresh). The trained visitor led in {n['trained_wins']} of 24 comparisons. {n['trained_reached']} trained and {n['fresh_reached']} fresh receivers reached 90% for at least {WINDOW} consecutive evaluations.

![Learning and retention curves](learning.svg)

By the end, the trained visitors averaged {n['trained_final']:.2%} locally and their younger copies averaged {n['fresh_final']:.2%}. When I paired the trained visitors with their old partners again, their average change from home performance before departure was {-100*n['home_loss']:+.2f} points.

In a second test I deliberately moved every familiar signal to a different food location. The trained visitors’ average advantage over fresh copies was {100*c['mean_advantage']:+.2f} points. This was a manufactured conflict.

There’s a catch. A receiver sees only the mark. When two partners use the same mark differently, even the best possible receiver faces a tradeoff. With equal time at home and abroad, the average ceiling was {n['joint_ceiling']:.2%} for neighboring partners and {c['joint_ceiling']:.2%} for the manufactured conflict. A drop at home alone cannot tell us whether an old memory was erased.

What if the receiver could see who was speaking?

*Exploratory, one training trajectory per condition per visitor. [Individual results](receivers.csv) · [Curves](curves.csv) · [Settings](summary.json). Draft prepared with ChatGPT.*
"""
    (out/'field-note-06.md').write_text(note, encoding='utf8')
    return dict(updates=UPDATES, batch=BATCH, splits=[5,6], window=WINDOW, results=results,
                checkpoints={path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
                             for path in paths})
