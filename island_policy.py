"""One shared recurrent controller per training replicate. Individual score functions."""
import numpy as np

from island import DIRECTION, Islands, N, TICKS, baseline, stream
from signaling import apply_adam

FEATURES = 27
PARAMETERS = FEATURES*15+4


def initialize(seed):
    x = stream(seed, 0, 0, 8).normal(0, .025, PARAMETERS)
    return dict(x=x, mx=np.zeros_like(x), sx=np.zeros_like(x))


def features(world, cells, memory):
    food, body, wall = (cells & 2) > 0, (cells & 4) > 0, cells == 0
    geo = np.stack([field @ DIRECTION for field in (food, body, wall)], axis=-1)
    scalar = np.stack([np.ones_like(world.energy), world.energy/100, food[:,:,12],
                       food.any(-1), body.any(-1), wall.any(-1)], axis=-1)
    incoming = world.inbox[:,:,None] == np.arange(1,9)
    x = np.concatenate([scalar, incoming, memory], axis=-1)
    # Trace of energy, current food, nearby food/bodies/walls and heard symbols.
    return x, geo, .75*memory + .25*x[:,:,1:14]


def sample(logits, gen):
    p = np.exp(logits-logits.max(-1, keepdims=True))
    p /= p.sum(-1, keepdims=True)
    actions = (gen.random(p.shape[:2])[:,:,None] >= p.cumsum(-1)[:,:,:-1]).sum(-1)
    return actions, (actions[:,:,None] == np.arange(p.shape[-1]))-p


def decide(world, cells, memory, weights, channel, scores=None, *, body_order=None):
    x, geo, memory = features(world, cells, memory)
    if body_order is not None:
        geo[..., 1] = np.take_along_axis(geo[..., 1], body_order, axis=-1)
    logits = x @ weights[:-4].reshape(FEATURES, 15)
    logits[:,:,1:5] += geo @ weights[-4:-1]
    logits[:,:,5] += weights[-1]*x[:,:,2]
    action, da = sample(logits[:,:,:6], world.rng[3])
    # Separate decision to speak. Eight marks must not give speech 8:1 prior odds.
    talk_logits = np.stack([np.zeros_like(logits[:,:,6]), logits[:,:,6]], axis=-1)
    talk, dt = sample(talk_logits, world.rng[4])
    symbol, ds = sample(logits[:,:,7:], world.rng[5])
    if channel == 'silent':
        talk.fill(0)
        dt.fill(0)
    if scores is not None:
        alive = world.energy > 0
        delta = np.concatenate([da, dt[:,:,1:], ds*talk[:,:,None]], axis=-1)
        delta *= alive[:,:,None]
        scores[:,:,:-4].reshape(*alive.shape, FEATURES, 15)[:] += x[:,:,:,None]*delta[:,:,None,:]
        scores[:,:,-4:-1] += np.einsum('bnd,bndk->bnk', delta[:,:,1:5], geo)
        scores[:,:,-1] += delta[:,:,5]*x[:,:,2]
    return action, talk*(symbol+1), memory


def episode(count, seed, split, index, channel, weights=None, training=False, trace=None, hide=False):
    world = Islands(count, seed, split, index)
    memory = np.zeros((count, N, 13))
    scores = np.zeros((count,N,PARAMETERS)) if training else None
    for t in range(TICKS):
        if not world.energy.any():
            break  # remaining live-agent ticks are all zero
        cells = world.observe()
        if hide:
            cells &= 3
        if weights is None:
            action = baseline(cells, world.rng[3].random(world.energy.shape), channel == 'forager')
            marks = np.zeros_like(action)
        else:
            action, marks, memory = decide(world, cells, memory, weights, channel, scores)
        if trace is not None:
            trace(t, world, action, marks)
        world.step(action, marks, 'silent' if weights is None else channel)
    return world, scores


def learn(seed, channel, updates, batch, log):
    state = initialize(seed)
    for i in range(updates):
        w, scores = episode(batch, seed, 1, i, channel, state['x'], True)
        means = improve(state, w, scores, i)
        log.writerow([seed,channel,i+1,means.mean()/TICKS,w.stats['meals'].sum(),
                      w.stats['emitted'].sum(),w.stats['decisions'].sum()])
    return state['x']


def improve(state, w, scores, i):
    batch = w.count
    # Independent islands supply a leave-one-island-out return baseline.
    means = w.lifetime.mean(axis=1)
    baseline_return = (means.sum()-means)/(batch-1)
    advantage = (w.lifetime-baseline_return[:,None])/TICKS
    ascent = np.einsum('bn,bnk->k', advantage, scores)/(batch*N)
    old = state['x'].copy()
    apply_adam(state, '', dict(x=-ascent), i+1)
    state['x'][:] = old + 10*(state['x']-old)
    return means
