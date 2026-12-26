"""G001-G. A paired experiment on first contact and episodic recall."""
import numpy as np

from signaling import apply_adam
from speakers import predict
from unreliable import BATCH, LENGTH, WIDTH, backward, gated, initialize, network, vocabulary

STEPS = 1024
EPISODES = 128
SEEDS = tuple(range(7101, 7109))
DRIFT = (0, 2, 4, 6, 8)


def stream(seed, split, step=0):
    return np.random.Generator(np.random.PCG64([2607, seed, split, step]))


def changes(mapping, gen):
    """Swap disjoint pairs with distinct meanings, keeping each dictionary balanced."""
    order = np.argsort(mapping, kind='stable').reshape(4, 2)
    sides = gen.permuted(order, axis=1).T
    cycle = gen.permutation(4)
    pairs = list(zip(sides[0, cycle], sides[1, np.roll(cycle, 1)]))
    gen.shuffle(pairs)
    result = [mapping.copy()]
    for i, j in pairs:
        row = result[-1].copy()
        row[i], row[j] = row[j], row[i]
        result.append(row)
    return np.stack(result)


def design(seed, count):
    gen = stream(seed, 0)
    pool = vocabulary()
    index = {tuple(row): i for i, row in enumerate(pool)}
    originals = gen.choice(len(pool), size=count, replace=False)
    paths = np.array([[index[tuple(row)] for row in changes(pool[i], gen)] for i in originals])
    available = gen.permutation(np.setdiff1d(np.arange(len(pool)), paths))
    # Three different intervening speakers per conversation, excluded from training.
    visitors = available[:3*count].reshape(3, count)
    train_ids = available[3*count:]
    if len(train_ids) < 8:
        raise ValueError('Insufficient training dictionaries')
    return paths, visitors, train_ids


def fit(seed, train_ids, steps=STEPS):
    models = {arm: initialize(seed, 'gru') for arm in ('fixed', 'meta')}
    history = []
    for i in range(steps):
        gen = stream(seed, 1, i)
        common = gen.choice(train_ids[:4], size=BATCH)
        mixed = common.copy()
        mixed[BATCH//2:] = gen.choice(train_ids[4:], size=BATCH//2)
        shape = (LENGTH, BATCH)
        batch = (np.broadcast_to(np.arange(BATCH), shape), gen.integers(8, size=shape),
                 np.zeros(shape, dtype=bool), gen.random(shape) < .30,
                 gen.integers(4, size=shape), None)
        for arm, ids in [('fixed', common), ('meta', mixed)]:
            state = models[arm]
            hit, log, _ = network(state, 'gru', vocabulary()[ids], batch, training=True)
            apply_adam(state, '', backward(state, log), i+1)
            history.append((seed, arm, i+1, int(hit.sum()), hit.size))
    return models, history


def converse(state, maps, marks, initial=None):
    """No gradients. Only mark, chosen patch and one honest feedback bit enter the GRU."""
    n = len(maps)
    h = np.zeros((n, WIDTH)) if initial is None else initial.copy()
    events, scores = [], []
    for m in marks:
        choice = predict(state, m, h).argmax(axis=1)
        hit = choice == maps[np.arange(n), m]
        event = m*8 + 2*choice + hit.astype(int)
        h, _ = gated(state, h, event)
        events.append(event)
        scores.append(hit)
    return np.stack(scores), np.stack(events), h


def recall(state, events):
    """Reconstruct the listener state from observable events only."""
    h = np.zeros((events.shape[1], WIDTH))
    for event in events:
        h, _ = gated(state, h, event)
    return h


def bayesian(maps, marks):
    """Uniform prior over all 2,520 balanced dictionaries. No source or drift hint."""
    candidates = vocabulary()
    alive = np.ones((len(maps), len(candidates)), dtype=bool)
    rows = np.arange(len(maps))
    scores = []
    for m in marks:
        guesses = candidates[:, m].T
        counts = np.stack([(alive & (guesses == k)).sum(axis=1) for k in range(4)], axis=1)
        choice = counts.argmax(axis=1)
        hit = choice == maps[rows, m]
        alive &= (guesses == choice[:, None]) == hit[:, None]
        if not alive.any(axis=1).all():
            raise ValueError('Ground truth eliminated')
        scores.append(hit)
    return np.stack(scores)


def evaluate(seed, paths, visitors, train_ids, models):
    pool = vocabulary()
    n = len(paths)
    marks = stream(seed, 2).integers(8, size=(LENGTH, n))
    home = pool[train_ids[np.arange(n) % 4]]
    away = pool[paths[:, 0]]
    scores = {}
    for task, maps in [('familiar', home), ('stranger', away)]:
        scores[task, -1, 'bayes'] = bayesian(maps, marks)
        for arm, state in models.items():
            hit, events, end = converse(state, maps, marks)
            scores[task, -1, arm] = hit
            if task == 'stranger' and arm == 'meta':
                saved = events.copy()
                last = end.copy()
    state = models['meta']
    h = last
    for k, ids in enumerate(visitors):
        interlude = stream(seed, 3, k).integers(8, size=(LENGTH, n))
        _, _, h = converse(state, pool[ids], interlude, h)
    restored = recall(state, saved)
    np.testing.assert_allclose(restored, last, atol=1e-12, rtol=0)
    starts = dict(reset=None, recall=restored, wrong=np.roll(restored, 1, axis=0), carry=h)
    reunion = stream(seed, 4).integers(8, size=(LENGTH, n))
    for j, level in enumerate(DRIFT):
        maps = pool[paths[:, j]]
        for arm, start in starts.items():
            scores['return', level, arm] = converse(state, maps, reunion, start)[0]
        scores['return', level, 'bayes'] = bayesian(maps, reunion)
    return scores
