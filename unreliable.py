"""G001-F. Balanced artificial speakers and noisy binary feedback."""
from functools import lru_cache
from itertools import permutations

import numpy as np

import speakers
from signaling import apply_adam

LENGTH = 24
NOISE = (0, .05, .15, .30)
REGIMES = ('none', 'single', 'repeated')
OVERLAP = dict(low=.25, moderate=.45, high=.60)
LIMITS = (1, 2, 3, 4, 6, 25)
STEPS = 512
BATCH = 64
EVAL = 256
WIDTH = 24


def rng(*key):
    return np.random.Generator(np.random.PCG64([2606, *key]))


@lru_cache(maxsize=1)
def vocabulary():
    return np.array(sorted(set(permutations((0, 0, 1, 1, 2, 2, 3, 3)))))


def roster(gen, size, target, exclude=()):
    """Select a roster by agreement only, before observing any outcomes."""
    pool = np.delete(np.arange(len(vocabulary())), list(exclude))
    best = None
    for _ in range(128):
        # Draw a cluster around a random anchor, then measure all pairwise agreements.
        anchor = gen.choice(pool)
        agreement = (vocabulary()[pool] == vocabulary()[anchor]).mean(axis=1)
        near = pool[(agreement >= target-.06) & (agreement < 1)]
        ids = np.r_[anchor, gen.choice(near, size-1, replace=False)]
        maps = vocabulary()[ids]
        i, j = np.triu_indices(size, 1)
        score = float((maps[i] == maps[j]).mean())
        error = abs(score-target)
        if best is None or error < best[0]:
            best = error, ids, score
    return best[1:]


def draws(gen, size, count, regime, noise):
    """Mark is uniform. Each speaker maps exactly two marks to each target."""
    shape = (LENGTH, count)
    start = gen.integers(size, size=count)
    boundary = gen.integers(8, 17, size=count)
    turns = np.arange(LENGTH)[:, None]
    repeated = gen.random(shape) < .2
    switches = ((regime == 1) & (turns == boundary)) | ((regime == 2) & repeated)
    switches[0] = False
    delta = gen.integers(1, size, size=shape)
    active = (start + np.cumsum(switches*delta, axis=0)) % size
    return (active, gen.integers(8, size=shape), gen.random(shape) < noise,
            gen.random(shape) < .3, gen.integers(4, size=shape), gen.integers(size, size=count))


def initialize(seed, arm):
    if arm == 'memory':
        return speakers.initialize(seed)
    gen = rng(seed, 1)
    shapes = dict(b=(8, 4), v=(8, WIDTH, 4), e=(64, 3*WIDTH), r=(WIDTH, 3*WIDTH))
    state = {}
    for key, shape in shapes.items():
        state[key] = gen.normal(0, .15, shape)
        for prefix in ('m', 's'):
            state[prefix+key] = np.zeros(shape)
    return state


def gated(state, h, event):
    """GRU with reset applied after the recurrent projection."""
    xz, xr, xc = np.split(state['e'][event], 3, axis=1)
    hz, hr, hc = np.split(h @ state['r'], 3, axis=1)
    z = 1/(1+np.exp(-xz-hz))
    reset = 1/(1+np.exp(-xr-hr))
    candidate = np.tanh(xc+reset*hc)
    return h + z*(candidate-h), (z, reset, hc, candidate)


def backward(state, log):
    grads = {k: np.zeros_like(state[k]) for k in 'berv'}
    future = np.zeros_like(log[0][4])
    rows = np.arange(len(future))
    for marks, _, actions, reward, h, event, _, p, cache in reversed(log):
        z, reset, hc, candidate = cache
        dc = future*z*(1-candidate**2)
        dz = future*(candidate-h)*z*(1-z)
        dr = dc*hc*reset*(1-reset)
        dx = np.concatenate([dz, dr, dc], axis=1)
        dh = np.concatenate([dz, dr, dc*reset], axis=1)
        np.add.at(grads['e'], event, dx)
        grads['r'] += h.T @ dh
        error = (p[rows, actions]-reward)/(len(rows)*len(log))
        np.add.at(grads['b'], (marks, actions), error)
        np.add.at(grads['v'], (marks, slice(None), actions), h*error[:, None])
        future = future*(1-z) + dh @ state['r'].T + state['v'][marks, :, actions]*error[:, None]
    return grads


def network(state, arm, maps, batch, training=False, trace=False):
    active, marks, flips, explore, guesses, _ = batch
    h = np.zeros((marks.shape[1], state['r'].shape[0]))
    log, scores, path = [], [], []
    for t, m in enumerate(marks):
        p = speakers.predict(state, m, h)
        choice = p.argmax(axis=1)
        if training:
            choice = np.where(explore[t], guesses[t], choice)
        hit = choice == maps[active[t], m]
        reward = (hit ^ flips[t]).astype(int)
        scores.append(hit)
        event = m*8 + choice*2 + reward
        if arm == 'memory':
            _, after = speakers.remember(state, h, m, choice, reward)
            cache = ()
        else:
            after, gates = gated(state, h, event)
            cache = (gates,)
        if training:
            log.append((m, None, choice, reward, h, event, after, p, *cache))
        if trace:
            # Same-mark counterfactual, never fed into the conversation.
            revised = speakers.predict(state, m, after).argmax(axis=1)
            path.append((choice, reward, revised, after))
        h = after
    return np.array(scores), log, path


def train(seed, maps, arm, steps=STEPS):
    state = initialize(seed, arm)
    for step in range(steps):
        gen = rng(seed, 2, step)
        batch = draws(gen, len(maps), BATCH, gen.integers(3, size=BATCH),
                      gen.choice(NOISE, size=BATCH))
        _, log, _ = network(state, arm, maps, batch, training=True)
        grads = speakers.backward(state, log) if arm == 'memory' else backward(state, log)
        apply_adam(state, '', grads, step+1)
    return state


def thresholds(maps, batch):
    active, marks, flips, _, _, initial = batch
    limits = np.array(LIMITS)[:, None]
    guess = np.tile(initial, (len(limits), 1))
    streak = np.zeros_like(guess)
    scores = []
    for t, m in enumerate(marks):
        hit = maps[guess, m] == maps[active[t], m]
        scores.append(hit)
        streak = np.where(hit ^ flips[t], 0, streak+1)
        change = streak >= limits
        guess = (guess+change) % len(maps)
        streak[change] = 0
    return np.stack(scores, axis=1)


def alternative(weights):
    return (weights.sum(axis=1, keepdims=True)-weights)/(weights.shape[1]-1)


def bayes(maps, batch, regime, noise):
    """Filter speaker and whether a single possible change has already occurred."""
    active, marks, flips, *_ = batch
    prior = np.full((marks.shape[1], len(maps)), 1/len(maps))
    changed = np.zeros_like(prior)
    scores = []
    for t, m in enumerate(marks):
        if regime == 'repeated' and t:
            prior = .8*prior + .2*alternative(prior)
        if regime == 'single' and 8 <= t <= 16:
            moving = prior/(17-t)
            changed += alternative(moving)
            prior -= moving
        predictions = maps[:, m].T
        probs = ((prior+changed)[:, :, None]*(predictions[:, :, None] == np.arange(4))).sum(1)
        choice = probs.argmax(axis=1)
        hit = choice == maps[active[t], m]
        scores.append(hit)
        match = (predictions == choice[:, None]) == (hit ^ flips[t])[:, None]
        likelihood = np.where(match, 1-noise, noise)
        prior *= likelihood
        changed *= likelihood
        norm = (prior+changed).sum(axis=1, keepdims=True)
        if np.any(norm <= 0):
            raise ValueError('Impossible observation')
        prior /= norm
        changed /= norm
    return np.array(scores)
