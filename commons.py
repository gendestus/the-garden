"""G003. Joint harvest is a property of food, never an extra learning reward."""
import numpy as np

from island import DIST, Islands, N, SIDE, TICKS, stream
from island_policy import PARAMETERS, decide

KINDS = ('berry', 'tree', 'large')
GAINS = np.array([24, 48, 72])


class Commons(Islands):
    def __init__(self, count, seed, split, index, joint=True):
        super().__init__(count, seed, split, index)
        gen = stream(seed, split, index, 77)
        # Three-cell spacing makes the five-cell harvest zones disjoint.
        grid = np.indices((6, 6)).reshape(2, -1).T * 3 + 8
        self.sites = np.broadcast_to(grid, (count, 36, 2))
        self.site_idx = self.flat(self.sites)
        self.ready = np.zeros_like(self.site_idx)
        self.kind = np.stack([gen.permutation(np.repeat(np.arange(3), 12))
                              for _ in range(count)])
        self.need = 1+self.kind if joint else np.ones_like(self.kind)
        starts = np.indices((18, 18)).reshape(2, -1).T + 7
        starts = starts[~np.isin(self.flat(starts), self.flat(grid))]
        self.pos = np.stack([gen.choice(starts, N, replace=False) for _ in range(count)])
        self.zone = np.full_like(self.field, -1)
        for offset in (0, 1, -1, SIDE+4, -SIDE-4):
            self.zone[self.rows, self.site_idx+offset] = np.arange(36)
        for key in (*KINDS, 'joint63', 'attempts', 'failed_quorum'):
            self.stats[key] = np.zeros(count, dtype=int)

    def observe(self):
        cells = super().observe()
        # Reuse the controller's eat-here bit for ripe sites within reach.
        cells[:, :, 12] |= (cells[:, :, DIST == 1] & 2).max(2)
        return cells

    def harvest(self, actions, alive, priority):
        site = self.zone[self.rows, self.flat(self.pos)]
        eligible = alive & (actions == 5) & (site >= 0) & (
            self.ready[self.rows, site] <= self.tick)
        same = (site[:, :, None] == site[:, None, :]) & eligible[:, None, :]
        need = self.need[self.rows, site]
        enough = same.sum(2) >= need
        rank = (same & (priority[:, None, :] < priority[:, :, None])).sum(2)
        winners = eligible & enough & (rank < need)
        leader = winners & (rank == 0)
        kind = self.kind[self.rows, site]
        row, agent = np.where(leader)
        self.ready[row, site[row, agent]] = self.tick+32
        for i, name in enumerate(KINDS):
            self.stats[name] += (leader & (kind == i)).sum(1)
        if self.tick < 63:
            self.stats['joint63'] += (leader & (need > 1)).sum(1)
        self.stats['attempts'] += eligible.sum(1)
        self.stats['failed_quorum'] += (eligible & ~enough).sum(1)
        return winners * GAINS[kind]


def episode(seed, weights, count, joint=True, mode='free', update=None, ticks=TICKS):
    training = update is not None
    w = Commons(count, seed, 80 if training else 81, update if training else 0, joint)
    memory = np.zeros((count, N, 13))
    scores = np.zeros((count, N, PARAMETERS)) if training else None
    channel = 'free_cut' if mode == 'blind' else mode
    for _ in range(ticks):
        if not w.energy.any():
            break
        cells = w.observe()
        if mode == 'blind':
            cells &= 3
        a, marks, memory = decide(w, cells, memory, weights, channel, scores)
        w.step(a, marks, channel)
    return w, scores
