"""G002-C. Hold the script fixed while changing its consequences."""
from types import SimpleNamespace

import numpy as np

from island import MOVES, N, SIDE, TICKS, stream
from island_policy import PARAMETERS, decide
from winter import landscape

ARMS = tuple(format(i, '03b') for i in range(8)) + ('random', 'dry', 'peers')


def habitat(count, seed, split, index, sites, layout):
    w = landscape(count, seed, split, index, sites, layout)
    # Draw a disjoint second patch set, then randomize which set bears food.
    other = landscape(count, seed, split+100, index, sites, layout)
    dry = other.sites.copy()
    gen = stream(seed, split, index, 40)
    for i in range(count):
        excluded = set(w.flat(np.vstack((w.pos[i], w.sites[i]))))
        while excluded.intersection(w.flat(dry[i])):
            dry[i] = landscape(1, seed, split+101, int(gen.integers(2**31)),
                               sites, layout).sites[0]
    swap = gen.random(count) < .5
    w.sites[swap], dry[swap] = dry[swap], w.sites[swap]
    w.site_idx = w.flat(w.sites)
    return w, dry


class FocalDraw:
    """Match the first occupant's draws in a full peer rollout."""
    def __init__(self, gen):
        self.gen = gen

    def random(self, shape):
        return self.gen.random((shape[0], N))[:, :1]


def advance(w, action, proposed, blocks, consumes):
    alive = w.energy[:, 0] > 0
    focal, others = w.pos[:, 0], w.pos[:, 1:]
    target = focal + MOVES[action]
    valid = alive & ((target >= 0) & (target < SIDE)).all(1)
    occupied = w.flat(others)
    if blocks:
        valid &= ~(occupied == w.flat(target)[:, None]).any(1)
    focal[valid] = target[valid]
    live = w.ready <= w.tick
    eaten = live & (w.site_idx == w.flat(focal)[:, None]) & (alive & (action == 5))[:, None]
    meal = eaten.any(1)
    w.ready[eaten] = w.tick + 32
    if consumes:
        taken = (occupied[:, :, None] == w.site_idx[:, None, :]).any(1) & live & ~eaten
        w.ready[taken] = w.tick + 32
        w.stats['taken'] += taken.sum(1)
    if blocks:
        clash = alive[:, None] & (w.flat(proposed) == w.flat(focal)[:, None])
        proposed[clash] = others[clash]
    others[:] = proposed
    w.energy[:, 0] = np.clip(w.energy[:, 0] - alive + 40*meal, 0, 100)
    w.lifetime[:, 0] += w.energy[:, 0] > 0
    w.stats['meals'] += meal
    w.tick += 1


def run(key, weights, arm, count, update=None, ticks=TICKS):
    if arm not in ARMS or (update is not None and arm == 'peers'):
        raise ValueError(arm)
    seed, sites, layout, _ = key
    split, index = (31, 0) if update is None else (32, update)
    w, dry = habitat(count, seed, split, index, sites, layout)
    gen = stream(seed, split, index, 41)
    visible, blocks, consumes = [v == '1' for v in (arm if arm.isdigit() else '100')]
    peer = arm == 'peers'
    size = N if peer else 1
    memory = np.zeros((count, size, 13))
    scores = None if update is None else np.zeros((count, 1, PARAMETERS))
    actor = SimpleNamespace(energy=w.energy[:, :1], inbox=w.inbox[:, :1],
                            rng=[FocalDraw(g) for g in w.rng])
    for name in ('taken', 'seen', 'toward', 'away', 'near_food', 'focal_meals'):
        w.stats[name] = np.zeros(count, dtype=int)
    for t in range(ticks):
        alive = w.energy[:, 0] > 0
        if not alive.any():
            break
        cells = w.observe()[:, :size]
        if not visible:
            cells &= 3
        a, marks, memory = decide(w if peer else actor, cells, memory, weights, 'silent', scores)
        action = a[:, 0]
        others = w.pos[:, 1:]
        delta = others - w.pos[:, :1]
        near = (abs(delta).max(2) <= 2) & (delta != 0).any(2) & (w.energy[:, 1:] > 0)
        seen = alive & near.any(1)
        before = np.where(near, abs(delta).sum(2), 99).min(1)
        after = np.where(near, abs(delta-MOVES[action][:, None]).sum(2), 99).min(1)
        w.stats['seen'] += seen
        w.stats['toward'] += seen & (after < before)
        w.stats['away'] += seen & (after > before)
        w.stats['near_food'] += seen & ((cells[:, 0] & 2) > 0).any(1)
        w.stats['focal_meals'] += alive & (action == 5) & ((cells[:, 0, 12] & 2) > 0)
        if peer:
            w.step(a, marks, 'silent')
            continue
        # Visit renewable patches on a clock independent of harvest.
        if t % 24 == 0:
            ids = gen.integers(sites, size=(count, N-1))
            goal = (dry if arm == 'dry' else w.sites)[w.rows, ids]
        coin = gen.random(ids.shape)
        if arm == 'random':
            proposed = np.clip(others + MOVES[1+(4*coin).astype(int)], 0, SIDE-1)
        else:
            diff = goal - others
            axis = (coin * abs(diff).sum(2) >= abs(diff[:, :, 0]))
            proposed = others + np.sign(diff) * np.stack((~axis, axis), axis=2)
        advance(w, action, proposed, blocks, consumes)
    w.lifetime = w.lifetime[:, :1]
    return w, scores
