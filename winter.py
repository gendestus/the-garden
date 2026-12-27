"""G002-B. Nested food maps, paired rollouts and behavioral diagnostics."""
import copy

import numpy as np

from island import Islands, MOVES, N, SIDE, TICKS, stream
from island_policy import FEATURES, PARAMETERS, decide, features

LEVELS = (6, 12, 36)
LAYOUTS = ('dispersed', 'clustered')
PRICES = (0, .25, 1)
STATS = 'visible approached withdrew hidden_approach hidden_withdraw hearing action_tv changed_action speaking_near speaking_far returns'.split()


def landscape(count, seed, split, index, sites, layout):
    if layout not in LAYOUTS or sites not in LEVELS:
        raise ValueError('Unknown landscape')
    w = Islands(count, seed, split, index)
    gen = stream(seed, split, index, 20)
    maps = []
    for positions in w.pos:
        blocked = positions[:,0]*SIDE + positions[:,1]
        ranked = gen.permutation(SIDE**2)
        ranked = ranked[~np.isin(ranked, blocked)]
        # Three centers, each in a different quadrant, away from the edge.
        quadrants = gen.permutation(4)[:3]
        centers = np.stack(divmod(quadrants, 2), axis=-1)*16 + gen.integers(4,12,(3,2))
        if layout == 'clustered':
            cells = np.stack(divmod(ranked, SIDE), axis=-1)
            d = ((cells[:,None,:]-centers)**2).sum(axis=2).min(axis=1)
            ranked = ranked[np.argsort(d, kind='stable')]
        maps.append(np.stack(divmod(ranked[:sites], SIDE), axis=-1))
    w.sites = np.stack(maps)
    w.ready = np.zeros((count,sites), dtype=int)
    w.site_idx = w.flat(w.sites)
    return w


def action_prob(w, cells, memory, weights):
    x, geo, _ = features(w, cells, memory)
    logits = x @ weights[:-4].reshape(FEATURES,15)[:,:6]
    logits[:,:,1:5] += geo @ weights[-4:-1]
    logits[:,:,5] += weights[-1]*x[:,:,2]
    p = np.exp(logits-logits.max(-1,keepdims=True))
    return p/p.sum(-1,keepdims=True)


class Audit:
    def __init__(self, count, seed):
        self.stats = {k: np.zeros(count) for k in STATS}
        self.hist = np.zeros((count,9,3))
        self.gen = stream(seed, 2, 0, 21)
        self.best = np.full(count,-1.)
        self.sample = np.full((count,4),-1,dtype=int)
        self.seen = np.zeros((count,N,N),bool)
        self.previous = self.seen.copy()

    def record(self, w, cells, memory, weights, action, marks, uniforms):
        alive = w.energy > 0
        delta = w.pos[:,None,:,:] - w.pos[:,:,None,:]
        near = (abs(delta).max(-1)<=2) & alive[:,:,None] & alive[:,None,:] & ~np.eye(N,dtype=bool)
        # A return is an ordered pair becoming visible again after at least one tick apart.
        self.stats['returns'] += (near & ~self.previous & self.seen).sum((1,2))
        self.seen |= near
        self.previous = near
        visible = near.any(-1)
        self.stats['visible'] += visible.sum(1)
        self.stats['speaking_near'] += ((marks>0) & visible).sum(1)
        self.stats['speaking_far'] += ((marks>0) & alive & ~visible).sum(1)
        # Compare the chosen destination to neighbors' CURRENT positions, before collision.
        d = np.where(near, abs(delta).sum(-1), 99).min(-1)
        after = np.where(near, abs(delta-MOVES[action][:,:,None,:]).sum(-1), 99).min(-1)
        self.stats['approached'] += (after<d).sum(1)
        self.stats['withdrew'] += (after>d).sum(1)
        def resample(p):
            return (uniforms[:,:,None] >= p.cumsum(-1)[:,:,:-1]).sum(-1)
        hidden = resample(action_prob(w, cells & 3, memory, weights))
        blind = np.where(near, abs(delta-MOVES[hidden][:,:,None,:]).sum(-1), 99).min(-1)
        self.stats['hidden_approach'] += (blind<d).sum(1)
        self.stats['hidden_withdraw'] += (blind>d).sum(1)
        food = ((cells & 2)>0).any(-1)
        row, slot = np.where(alive)
        np.add.at(self.hist, (row, marks[row,slot]), np.stack(
            [np.ones(len(row)), food[row,slot], w.energy[row,slot]], axis=1))

        heard = alive & (w.inbox>0)
        self.stats['hearing'] += heard.sum(1)
        if heard.any():
            p = action_prob(w, cells, memory, weights)
            old = w.inbox
            w.inbox = np.zeros_like(old)
            q = action_prob(w, cells, memory, weights)
            w.inbox = old
            # Total variation distance between current action distributions.
            self.stats['changed_action'] += ((resample(q)!=action) & heard).sum(1)
            self.stats['action_tv'] += (.5*abs(p-q).sum(-1)*heard).sum(1)
            keys = np.where(heard, self.gen.random(heard.shape), -1.)
            slot = keys.argmax(1)
            rows = np.flatnonzero(keys.max(1)>self.best)
            self.best[rows] = keys[rows,slot[rows]]
            self.sample[rows] = np.stack([np.full(len(rows),w.tick),slot[rows],
                                          old[rows,slot[rows]],action[rows,slot[rows]]],axis=1)


def rollout(seed, count, sites, layout, price, weights, mode='normal', update=None, sample=None):
    training = update is not None
    w = landscape(count,seed,1 if training else 2,update or 0,sites,layout)
    memory = np.zeros((count,N,13))
    scores = np.zeros((count,N,PARAMETERS)) if training else None
    audit = Audit(count,seed) if mode == 'audit' else None
    counter = np.full(count,-1,dtype=int)
    channel = {'normal':'vocal','audit':'vocal','omit':'vocal','hidden':'vocal',
               'muted':'cut','shuffled':'scrambled'}[mode]
    for tick in range(TICKS):
        if not w.energy.any():
            break
        cells = w.observe()
        if mode == 'hidden':
            cells &= 3
        if mode == 'omit':
            rows = np.flatnonzero(sample[:,0]==tick)
            slot = sample[rows,1]
            np.testing.assert_array_equal(w.inbox[rows,slot], sample[rows,2])
            w.inbox[rows,slot] = 0
        if audit is not None:
            uniforms = copy.deepcopy(w.rng[3]).random(w.energy.shape)
        action, marks, new = decide(w,cells,memory,weights,channel,scores)
        if mode == 'omit':
            counter[rows] = action[rows,slot]
        if audit is not None:
            audit.record(w,cells,memory,weights,action,marks,uniforms)
        memory = new
        w.step(action,marks,channel,price=price)
    return w, scores, audit, counter


def prediction(hist, column, symbols):
    """Two-fold cross-fit. Positive reduction in mean squared error beats a constant."""
    errors = []
    for parity in (0,1):
        train, test = [hist[p::2].sum(0) for p in (parity, 1-parity)]
        if symbols:
            train, test = train[1:], test[1:]
        else:
            train, test = [np.stack([x[0],x[1:].sum(0)]) for x in (train,test)]
        if not train[:,0].sum() or not test[:,0].sum():
            return None
        prior = train[:,column].sum()/train[:,0].sum()
        estimates = (train[:,column]+prior)/(train[:,0]+1)
        gain = ((prior**2-estimates**2)*test[:,0] -
                2*(prior-estimates)*test[:,column]).sum()/test[:,0].sum()
        errors.append(gain)
    return float(np.mean(errors))
