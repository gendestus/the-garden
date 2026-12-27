"""G002-D. Paired ghost interventions on frozen G002-B policies."""
from types import SimpleNamespace

import numpy as np

from company import FocalDraw, advance, habitat
from island import MOVES, N, SIDE, TICKS, stream
from island_policy import decide

ARMS = ('solo', 'random', 'stationary', 'teleport', 'disabled', 'inverted', 'noise')
PREFIX = 63
ROTATIONS = np.array([[0,1,2,3], [2,3,1,0], [1,0,3,2], [3,2,0,1]])
FIELDS = ('lifetime unique moves revisits loops discoveries meals gaps gap_distance '
          'first_encounter post64 unique63 moves63 revisits63 loops63 discoveries63').split()


def short_cycle(path, t):
    # Two complete repetitions of a nonconstant period of 2 or 4 steps.
    hit = np.zeros(path.shape[1], bool)
    for period in (2, 4):
        if t >= 2*period:
            recent = path[t-period:t+1]
            prior = path[t-2*period:t-period+1]
            hit |= (recent == prior).all(0) & (recent != recent[0]).any(0)
    return hit


def trial(key, weights, arm, count, split=51):
    if arm not in ARMS:
        raise ValueError(arm)
    seed, sites, layout, _ = key
    w, _ = habitat(count, seed, split, 0, sites, layout)
    walk, jump, noise = [stream(seed, split, 0, i) for i in (61, 62, 63)]
    x = np.array(weights, dtype=float, copy=True)
    if arm in ('disabled', 'inverted'):
        x[-3] *= 0 if arm == 'disabled' else -1
    actor = SimpleNamespace(energy=w.energy[:, :1], inbox=w.inbox[:, :1],
                            rng=[FocalDraw(g) for g in w.rng])
    memory = np.zeros((count, 1, 13))
    rows = np.arange(count)
    visited = np.zeros_like(w.field, bool)
    path = np.zeros((TICKS+1, count), int)
    path[0] = w.flat(w.pos[:, 0])
    visited[rows, path[0]] = True
    found = np.zeros_like(w.ready, bool)
    last_meal = np.zeros(count, int)
    m = {k: np.zeros(count, int) for k in FIELDS}
    m['unique'][:] = 1
    m['first_encounter'][:] = -1
    for t in range(TICKS):
        alive = w.energy[:, 0] > 0
        if not alive.any():
            break
        others = w.pos[:, 1:]
        if arm == 'teleport' and t and t % 8 == 0:
            others[:] = jump.integers(SIDE, size=others.shape)
        cells = w.observe()[:, :1]
        near = ((cells[:, 0] & 4) != 0).any(1)
        m['first_encounter'][alive & near & (m['first_encounter'] < 0)] = t
        if arm == 'solo':
            cells &= 3
        order = ROTATIONS[noise.integers(4, size=count), None] if arm == 'noise' else None
        found |= alive[:, None] & (w.ready <= t) & (
            abs(w.sites-w.pos[:, :1]).max(2) <= 2)
        action, _, memory = decide(actor, cells, memory, x, 'silent', body_order=order)
        proposed = others.copy()
        if arm not in ('stationary', 'teleport'):
            step = walk.integers(1, 5, size=others.shape[:2])
            proposed = np.clip(others+MOVES[step], 0, SIDE-1)
        advance(w, action[:, 0], proposed, False, False)
        path[t+1] = w.flat(w.pos[:, 0])
        moved = alive & (path[t+1] != path[t])
        repeat = visited[rows, path[t+1]]
        m['moves'] += moved
        m['revisits'] += moved & repeat
        m['unique'] += moved & ~repeat
        visited[rows, path[t+1]] = True
        m['loops'] += alive & short_cycle(path, t+1)
        meal = w.stats['meals'] > m['meals']
        gap = meal & (m['meals'] > 0)
        m['gap_distance'] += gap * (m['moves']-last_meal)
        m['gaps'] += gap
        last_meal[meal] = m['moves'][meal]
        m['meals'] += meal
        m['discoveries'] = found.sum(1)
        if t+1 == PREFIX:
            for field in ('unique','moves','revisits','loops','discoveries'):
                m[field+'63'] = m[field].copy()
    m['lifetime'] = w.lifetime[:, 0]
    first = m['first_encounter']
    m['post64'] = np.where((first >= 0) & (first <= TICKS-64),
                           np.minimum(64, m['lifetime']-first), -1)
    return np.column_stack([m[k] for k in FIELDS])
