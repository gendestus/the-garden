"""G002 pilot. Vectorized islands with simultaneous movement and local broadcasts."""
import numpy as np

SIDE, N, SITES, TICKS = 32, 16, 12, 512
CHANNELS = ('silent', 'vocal', 'scrambled', 'free', 'cut')
MOVES = np.array([[0,0], [-1,0], [1,0], [0,-1], [0,1], [0,0]])
CROP = np.array([(i,j) for i in range(-2,3) for j in range(-2,3)])
WINDOW = CROP[:,0]*(SIDE+4) + CROP[:,1]
DIST = abs(CROP).sum(1)
# Geometric basis, one column per cardinal direction.
DIRECTION = np.maximum(CROP @ MOVES[1:5].T, 0) / np.maximum(1, DIST[:,None])**2


def stream(seed, split, index, purpose):
    return np.random.default_rng([2702, seed, split, index, purpose])


class Islands:
    def __init__(self, count, seed, split, index):
        self.count = count
        self.tick = 0
        self.rows = np.arange(count)[:,None]
        self.grid = np.zeros((count, SIDE+4, SIDE+4), dtype=np.int8)
        self.grid[:, 2:-2, 2:-2] = 1
        self.field = self.grid.reshape(count,-1)
        gen = stream(seed, split, index, 0)
        ids = np.stack([gen.choice(SIDE**2, N+SITES, replace=False) for _ in range(count)])
        coords = np.stack(divmod(ids, SIDE), axis=-1)
        self.pos = coords[:,:N].copy()
        self.sites = coords[:,N:].copy()
        self.site_idx = self.flat(self.sites)
        self.ready = np.zeros((count, SITES), dtype=int)
        self.energy = np.full((count,N), 64)
        self.inbox = np.zeros_like(self.energy)
        self.lifetime = np.zeros_like(self.energy)
        self.rng = [stream(seed, split, index, i) for i in range(1, 7)]
        self.stats = {k: np.zeros(count, dtype=int) for k in
                      'decisions meals emitted cost delivered altered contests adjacent'.split()}
        self.symbols = np.zeros((count, 8), dtype=int)

    @staticmethod
    def flat(pos):
        return (pos[...,0]+2)*(SIDE+4) + pos[...,1]+2

    def observe(self):
        # Bit 0 is land, bit 1 food, bit 2 occupancy. Ignore one's own body.
        self.field &= 1
        self.field[self.rows, self.site_idx] |= ((self.ready <= self.tick)*2).astype(np.int8)
        row, agent = np.where(self.energy > 0)
        self.field[row, self.flat(self.pos)[row,agent]] |= 4
        cells = self.field[self.rows[:,:,None], self.flat(self.pos)[:,:,None]+WINDOW]
        cells[:,:,12] &= 3
        return cells

    def harvest(self, actions, alive, priority):
        food = (self.flat(self.pos)[:,:,None] == self.site_idx[:,None,:])
        eaten = food & (self.ready[:,None,:] <= self.tick) & ((actions == 5) & alive)[:,:,None]
        self.ready[eaten.any(axis=1)] = self.tick+32
        meals = eaten.any(axis=2)
        return 40*meals

    def step(self, actions, marks, channel, *, price=None):
        if channel not in CHANNELS and channel not in ('free_shuffle','free_cut'):
            raise ValueError(channel)
        alive = self.energy > 0
        marks = np.where(alive & (channel != 'silent'), marks, 0)
        speaking = marks > 0
        bill = speaking & (channel not in ('free', 'free_shuffle','free_cut'))
        if price is not None:
            if price not in (0, .25, 1):
                raise ValueError(price)
            bill = speaking * price
            if self.stats['cost'].dtype.kind != 'f':
                self.stats['cost'] = self.stats['cost'].astype(float)
        # Draw every stream at every tick, even when a channel is disabled.
        priority = self.rng[0].random(alive.shape).argsort(axis=1)
        tie = self.rng[1].random((*alive.shape,N))
        order = self.rng[2].random(alive.shape)
        distance = abs(self.pos[:,:,None,:]-self.pos[:,None,:,:]).sum(axis=-1)
        neighbor = (distance > 0) & alive[:,None,:]
        adjacent = ((distance == 1) & neighbor).any(axis=-1) & alive
        # Both collisions and transmission use positions at the start of this tick.
        target = self.pos + MOVES[actions]
        inside = ((target >= 0) & (target < SIDE)).all(axis=-1)
        t = self.flat(target)
        occupied = ((t[:,:,None] == self.flat(self.pos)[:,None,:]) & alive[:,None,:]).any(-1)
        valid = alive & inside & ~occupied
        rivals = (t[:,:,None] == t[:,None,:]) & valid[:,None,:]
        lost = (rivals & (priority[:,None,:] > priority[:,:,None])).any(-1)
        move = valid & ~lost
        self.pos[move] = target[move]

        gain = self.harvest(actions, alive, priority)
        meals = gain > 0
        self.energy = np.clip(self.energy-alive.astype(int)-bill+gain, 0, 100)
        self.lifetime += self.energy > 0

        possible = neighbor & (distance <= 4) & speaking[:,None,:]
        source = np.where(possible, distance+tie, 10).argmin(axis=2)
        recipients = possible.any(axis=2) & (self.energy > 0)
        sent = marks.copy()
        if channel in ('scrambled', 'free_shuffle'):
            # Shuffle among actual speakers in each island. Preserve silence and timing.
            row, slots = np.where(speaking)
            perm = np.where(speaking, order, 2).argsort(axis=1)
            ranks = speaking.cumsum(axis=1)-1
            sent[row,slots] = marks[row,perm[row,ranks[row,slots]]]
        if channel in ('cut','free_cut'):
            recipients.fill(False)
        self.inbox = np.where(recipients, sent[self.rows,source], 0)
        altered = recipients & (self.inbox != marks[self.rows,source])
        for key, values in zip(self.stats, (alive, meals, speaking, bill, recipients,
                                           altered, valid & lost, adjacent)):
            self.stats[key] += values.sum(axis=1)
        np.add.at(self.symbols, (self.rows.repeat(N,1)[speaking], marks[speaking]-1), 1)
        self.tick += 1


def baseline(cells, uniform, greedy):
    action = (uniform*6).astype(int)
    if greedy:
        food = (cells & 2) != 0
        scores = food @ DIRECTION
        chase = 1+scores.argmax(-1)
        action = np.where(food.any(-1), chase, action)
        action[food[:,:,12]] = 5
    return action
