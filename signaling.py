"""G001 reference learner. Rows of a first-layer weight matrix are one-hot projections."""
import numpy as np

BATCH = 512
EVAL = 8192
STREAMS = dict(sender=0, receiver=1, target=2, emit=3, choose=4, noise=5, shuffle=6)


def rng(seed, split, step, name):
    return np.random.Generator(np.random.PCG64([seed, split, step, STREAMS[name]]))


def initialize(seed):
    state = dict(seed=seed, step=0, baseline=.25)
    for role, inputs, outputs in [('sender', 4, 8), ('receiver', 8, 4)]:
        gen = rng(seed, 0, 0, role)
        for key, shape in [('w', (inputs, 32)), ('b', (32,)),
                           ('v', (32, outputs)), ('c', (outputs,))]:
            value = np.zeros(shape, dtype=np.float32)
            if len(shape) == 2:
                bound = np.sqrt(6 / sum(shape))
                value[:] = gen.uniform(-bound, bound, shape)
            state[role + key] = value
            for moment in ('m', 's'):
                state[moment + role + key] = np.zeros_like(value)
    return state


def policy(state, role):
    hidden = np.tanh(state[role+'w'] + state[role+'b'])
    logits = hidden @ state[role+'v'] + state[role+'c']
    weights = np.exp(logits - logits.max(axis=1, keepdims=True))
    return hidden, weights / weights.sum(axis=1, keepdims=True)


def sample(table, obs, u):
    cdf = table.cumsum(axis=1)[:, :-1]
    return (u[:, None] >= cdf[obs]).sum(axis=1)


def reward(target, choice):
    return (target == choice).astype(np.float32)


def receive(state, target, delivered, uniform):
    receiver = policy(state, 'receiver')
    choice = sample(receiver[1], delivered, uniform)
    return receiver, choice, reward(target, choice)


def trial(state, condition, evaluation=False):
    seed = int(state['seed'])
    split, step, size = (2, 0, EVAL) if evaluation else (1, int(state['step']), BATCH)

    def stream(name):
        return rng(seed, split, step, name)

    target = stream('target').integers(4, size=size)
    sender = policy(state, 'sender')
    emitted = sample(sender[1], target, stream('emit').random(size))
    source = np.arange(size)
    if condition == 'cut':
        source.fill(-1)
        delivered = stream('noise').integers(8, size=size)
    elif condition == 'shuffled' and evaluation:
        source = stream('shuffle').permutation(size)
        delivered = emitted[source]
    elif condition == 'intact':
        delivered = emitted
    else:
        raise ValueError(condition)
    uniform = stream('choose').random(size)
    receiver, choice, outcome = receive(state, target, delivered, uniform)
    rows = dict(target=target, emitted=emitted, delivered=delivered, source_trial=source,
                receiver_uniform=uniform, choice=choice, reward=outcome)
    return sender, receiver, rows


def gradients(output_weights, forward, obs, action, advantage):
    hidden, table = forward
    p = table[obs]
    logp = np.log(p)
    entropy = -(p * logp).sum(axis=1, keepdims=True)
    # Differentiate -advantage * log p(action) - 0.01 * entropy.
    delta = p.copy()
    delta[np.arange(len(obs)), action] -= 1
    delta *= advantage[:, None]
    delta += .01 * p * (logp + entropy)
    dz = np.zeros_like(table)
    np.add.at(dz, obs, delta / len(obs))
    dh = (dz @ output_weights.T) * (1 - hidden**2)
    return dict(w=dh, b=dh.sum(axis=0), v=hidden.T @ dz, c=dz.sum(axis=0)), float(entropy.mean())


def apply_adam(state, role, grads, step):
    for suffix, grad in grads.items():
        if not np.isfinite(grad).all():
            raise FloatingPointError(f'{role} at {step}')
        key = role + suffix
        m, v = state['m'+key], state['s'+key]
        m[:] = .9*m + .1*grad
        v[:] = .999*v + .001*grad**2
        state[key] -= .003 * (m/(1-.9**step)) / (np.sqrt(v/(1-.999**step)) + 1e-8)


def update(state, condition):
    sender, receiver, rows = trial(state, condition)
    step = int(state['step']) + 1
    baseline = float(state['baseline'])
    advantage = rows['reward'] - baseline
    scores = []
    for role, forward, x, y in [('sender', sender, 'target', 'emitted'),
                                ('receiver', receiver, 'delivered', 'choice')]:
        grads, entropy = gradients(state[role+'v'], forward, rows[x], rows[y], advantage)
        scores.append(entropy)
        apply_adam(state, role, grads, step)
    score = float(rows['reward'].mean())
    state.update(step=step, baseline=.95*baseline + .05*score)
    return [step, step*BATCH, score, *scores, baseline]


def checks():
    """G000. No pilot or confirmation seed is accessed."""
    seed, n = 77, 65536
    state = initialize(seed)
    target = rng(seed, 3, 0, 'target').integers(4, size=n)
    noise = rng(seed, 3, 0, 'noise').integers(8, size=n)
    shuffled = target[rng(seed, 3, 0, 'shuffle').permutation(n)]
    np.testing.assert_array_equal(reward(np.arange(4)[:, None], np.arange(4)), np.eye(4))
    np.testing.assert_array_equal(np.sort(shuffled), np.sort(target))
    marks = np.tile(np.arange(8), 4)
    # Hold delivery fixed across all four target blocks. Receiver has no target input.
    (_, p), choices, _ = receive(state, np.repeat(np.arange(4), 8), marks, np.full(32, .37))
    for values in (marks, p[marks], choices):
        blocks = values.reshape(4, -1)
        np.testing.assert_array_equal(blocks, np.tile(blocks[0], (4, 1)))
    oracle = sample(np.eye(4), target, np.full(n, .5))
    np.testing.assert_array_equal(reward(target, oracle), np.ones(n))
    rates = {}
    for name, choice in [('fixed', 0), ('shuffle', shuffled), ('noise', noise % 4)]:
        rates[name] = float(reward(target, choice).mean())
        if not .24 <= rates[name] <= .26:
            raise ValueError(rates)
    return dict(trials=n, oracle=1., controls=rates, isolation_cases=32)
