"""G003-C. Intervene on speech without changing the trained controllers."""
from collections import deque
from types import SimpleNamespace

import numpy as np

from commons import Commons, KINDS, N, TICKS, stream
from island_policy import decide

ARMS = ('natural','silent','collapse','timing','speakers','continuous','random','delay','shuffle')
EVENTS = ('all', *KINDS, 'before_joint', 'after_failure')
FIELDS = ('survival','joint63','tree','large','decisions','emitted','heard','altered')


def retime(tape, rng):
    """-1 denotes dead. Choose new live slots without changing symbol order."""
    result = np.minimum(tape, 0)
    for i,j in np.ndindex(tape.shape[1:]):
        track = tape[:,i,j]
        words = track[track > 0]
        slots = rng.choice(np.flatnonzero(track >= 0), len(words), replace=False)
        result[np.sort(slots),i,j] = words
    return result


def relocate(marks, alive, rng):
    # Permute silence and marks together, within each island's living slots.
    perm = np.where(alive, rng.random(alive.shape), 2).argsort(1)
    ranks = alive.cumsum(1)-1
    return np.where(alive, np.take_along_axis(marks, np.take_along_axis(perm,ranks,1),1), 0)


def choose(w, memory, weights, guest):
    cells = w.observe()
    if guest is None:
        return decide(w, cells, memory, weights, 'free')
    # Draw in full island order so changing partners never changes slot uniforms.
    draws = [g.random(w.energy.shape) for g in w.rng[3:6]]
    results = []
    for slots, x in ((slice(0,N//2),weights),(slice(N//2,None),guest)):
        view = SimpleNamespace(energy=w.energy[:,slots], inbox=w.inbox[:,slots])
        view.rng = [None]*3+[SimpleNamespace(random=lambda shape, v=d[:,slots]: v) for d in draws]
        results.append(decide(view,cells[:,slots],memory[:,slots],x,'free'))
    return tuple(np.concatenate(pair, axis=1) for pair in zip(*results))


class Profile:
    def __init__(self, shape):
        self.words = {event:np.zeros(9,dtype=int) for event in EVENTS}
        self.responses = np.zeros((9,6),dtype=int)
        self.previous = np.zeros(shape,dtype=int)
        self.failure = np.zeros(shape,bool)

    def record(self, w, site, ripe, alive, marks, actions, heard, old_energy):
        harvested = w.ready[w.rows,site] == w.tick+31
        kind = w.kind[w.rows,site]
        attempt = ripe & (actions == 5)
        # With free speech, only winners gain energy, even at the cap.
        won = attempt & (kind > 0) & (w.energy > old_energy-1)
        masks = {'all':alive, 'after_failure':alive & self.failure}
        for k,label in enumerate(KINDS):
            masks[label] = ripe & (kind == k)
        for label,mask in masks.items():
            self.words[label] += np.bincount(marks[mask], minlength=9)
        if w.tick > 1:
            self.words['before_joint'] += np.bincount(self.previous[won], minlength=9)
        self.previous = marks.copy()
        self.failure = attempt & ~harvested
        self.responses += np.bincount((6*heard+actions)[alive],minlength=54).reshape(9,6)


def rollout(seed, weights, count, split, arm='natural', dominant=1, frequencies=None,
            tape=None, guest=None, audit=False, ticks=TICKS):
    if arm not in ARMS and arm != 'replay':
        raise ValueError(arm)
    w = Commons(count,seed,split,0)
    rng = stream(seed,split,0,94)
    memory = np.zeros((count,N,13))
    profile = Profile(w.energy.shape) if audit else None
    recording = np.full((ticks,count,N),-1,dtype=np.int8) if audit else None
    if arm == 'timing':
        tape = retime(tape,rng)
    queue = deque(np.zeros_like(w.inbox) for _ in range(4))
    w.stats['heard'] = np.zeros(count,int)
    for t in range(ticks):
        alive = w.energy > 0
        if not alive.any():
            break
        actions, marks, memory = choose(w,memory,weights,guest)
        if audit:
            recording[t] = np.where(alive,marks,-1)
            site = w.zone[w.rows,w.flat(w.pos)]
            ripe = alive & (site >= 0) & (w.ready[w.rows,site] <= t)
            old_energy, heard = w.energy.copy(), w.inbox.copy()
        if arm == 'silent':
            marks.fill(0)
        elif arm == 'collapse':
            marks[marks > 0] = dominant
        elif arm == 'continuous':
            marks.fill(dominant)
        elif arm == 'random':
            marks = rng.choice(9,size=alive.shape,p=frequencies)
        elif arm == 'speakers':
            marks = relocate(marks,alive,rng)
        elif arm in ('timing','replay'):
            marks = np.maximum(tape[t],0)
        w.step(actions,marks,'free_shuffle' if arm == 'shuffle' else 'free')
        if arm == 'delay':
            queue.append(w.inbox)
            w.inbox = np.where(w.energy > 0,queue.popleft(),0)
        w.stats['heard'] += (w.inbox > 0).sum(1)
        if audit:
            profile.record(w,site,ripe,alive,marks,actions,heard,old_energy)
    w.stats['survival'] = w.lifetime.mean(1)
    data = np.column_stack([w.stats[k] for k in FIELDS])
    return data, profile, recording
