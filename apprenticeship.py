"""G003-B. Observe a failed harvest and the decisions that follow it."""
import numpy as np

from commons import Commons, N, TICKS
from island_policy import decide

COUNTS = ('starts', 'waiting', 'wait_marks', 'other_ripe', 'other_marks',
          'opportunities', 'approaches', 'departures', 'retries', 'resolved')


class Watch:
    def __init__(self, world):
        self.pending = np.full_like(world.energy, -1)
        self.counts = {k: np.zeros(world.count, dtype=int) for k in COUNTS}

    def step(self, w, action, marks, channel):
        alive = w.energy > 0
        site = w.zone[w.rows, w.flat(w.pos)]
        ripe = alive & (site >= 0) & (w.ready[w.rows, site] <= w.tick) & (
            w.need[w.rows, site] > 1)
        waiting = ripe & (site == self.pending)
        other = ripe & ~waiting
        before = w.pos.copy()
        delta = before[:, :, None] - before[:, None, :]
        visible = (abs(delta).max(3) <= 2) & waiting[:, None, :] & ~np.eye(N, dtype=bool)
        opportunity = alive & ~waiting & visible.any(2)
        distance = np.where(visible, abs(delta).sum(3), 99).min(2)

        w.step(action, marks, channel)

        # An eligible eat action cannot move. A still-ripe site lacked quorum.
        harvested = w.ready[w.rows, site] == w.tick-1+32
        failed = ripe & (action == 5) & ~harvested
        after = w.zone[w.rows, w.flat(w.pos)]
        persists = (waiting | failed) & ~harvested & (after == site) & (w.energy > 0)
        self.pending = np.where(persists, site, -1)
        change = w.pos[:, :, None] - before[:, None, :]
        new_distance = np.where(visible, abs(change).sum(3), 99).min(2)
        events = dict(starts=failed & ~waiting, waiting=waiting,
                      wait_marks=waiting & (marks > 0), other_ripe=other,
                      other_marks=other & (marks > 0), opportunities=opportunity,
                      approaches=opportunity & (new_distance < distance),
                      departures=opportunity & (new_distance > distance),
                      retries=waiting & (action == 5), resolved=waiting & harvested)
        for key, mask in events.items():
            self.counts[key] += mask.sum(1)


def evaluate(seed, weights, count, mode, ticks=TICKS):
    world = Commons(count, seed, 81, 0)
    memory = np.zeros((count, N, 13))
    watch = Watch(world)
    channel = 'free_cut' if mode == 'blind' else mode
    for _ in range(ticks):
        if not world.energy.any():
            break
        cells = world.observe()
        if mode == 'blind':
            cells &= 3
        action, marks, memory = decide(world, cells, memory, weights, channel)
        watch.step(world, action, marks, channel)
    world.stats.update(watch.counts)
    world.stats['survival'] = world.lifetime.mean(1)
    return world
