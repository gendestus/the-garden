"""G001-E · Who is speaking? Recurrent bandit with binary feedback."""
import numpy as np

from signaling import apply_adam

ARMS = ('blind', 'identity', 'memory')
WIDTH = 12
STEPS = 512
BATCH = 64
EVAL = 2048
LENGTH = 24
OFFSETS = np.arange(-4, 9)


def initialize(seed):
    gen = np.random.default_rng([seed, 7, 0])
    shapes = dict(b=(8, 4), u=(8, 2, 4), e=(64, WIDTH),
                  r=(WIDTH, WIDTH), v=(8, WIDTH, 4))
    state = {}
    for key, shape in shapes.items():
        state[key] = gen.normal(0, .15, shape)
        for prefix in ('m', 's'):
            state[prefix+key] = np.zeros(shape)
    state['r'] += .65*np.eye(WIDTH)
    return state


def schedule(seed, count, length, step, split):
    """No schedule or generator state is passed to the model."""
    gen = np.random.default_rng([seed, 7, split, step])
    return (gen.integers(2, size=count), gen.integers(8, 16, size=count),
            gen.integers(2, size=count).astype(bool), gen.integers(4, size=(length, count)),
            gen.random((length, count)), gen.random((length, count)),
            gen.integers(4, size=(length, count)))


def predict(state, marks, hidden=None, identity=None):
    logits = state['b'][marks]
    if identity is not None:
        logits += state['u'][marks, identity]
    if hidden is not None:
        logits += np.einsum('bi,bij->bj', hidden, state['v'][marks])
    return 1/(1+np.exp(-logits))


def remember(state, hidden, marks, choices, wins):
    event = 8*marks + 2*choices + wins
    return event, np.tanh(hidden @ state['r'] + state['e'][event])


def play(state, arm, senders, draws, switch=None, training=False):
    initial, boundary, change, targets, uniforms, explore, guesses = draws
    if arm not in ARMS:
        raise ValueError(arm)
    if switch is not None:
        change = np.full_like(change, switch)
    hidden = np.zeros((len(initial), WIDTH)) if arm == 'memory' else None
    cdf = senders.cumsum(axis=2)[:, :, :-1]
    log, rewards = [], []
    for t, target in enumerate(targets):
        speaker = initial ^ ((t >= boundary) & change)
        marks = (uniforms[t, :, None] >= cdf[speaker, target]).sum(axis=1)
        identity = speaker if arm == 'identity' else None
        probabilities = predict(state, marks, hidden, identity)
        choices = probabilities.argmax(axis=1)
        if training:
            choices = np.where(explore[t] < .30, guesses[t], choices)
        wins = (choices == target).astype(int)
        rewards.append(wins)
        event, after = (None, None) if hidden is None else remember(state, hidden, marks, choices, wins)
        if training:
            log.append((marks, identity, choices, wins, hidden, event, after, probabilities))
        hidden = after
    return np.array(rewards), log


def backward(state, log):
    """Binary cross entropy on chosen actions, treating sampled trajectories as fixed."""
    grads = {key: np.zeros_like(state[key]) for key in 'buerv'}
    batch = len(log[0][0])
    rows = np.arange(batch)
    future = np.zeros((batch, WIDTH))
    for marks, identity, choices, wins, hidden, event, after, p in reversed(log):
        error = (p[rows, choices] - wins)/(batch*len(log))
        np.add.at(grads['b'], (marks, choices), error)
        if identity is not None:
            np.add.at(grads['u'], (marks, identity, choices), error)
        if hidden is not None:
            dz = future * (1-after**2)
            np.add.at(grads['e'], event, dz)
            grads['r'] += hidden.T @ dz
            np.add.at(grads['v'], (marks, slice(None), choices), hidden*error[:, None])
            future = dz @ state['r'].T + state['v'][marks, :, choices]*error[:, None]
    return grads


def learn(seed, arm, senders, steps=STEPS):
    state = initialize(seed)
    history = []
    for i in range(steps):
        draws = schedule(seed, BATCH, LENGTH, i, 1)
        rewards, log = play(state, arm, senders, draws, training=True)
        apply_adam(state, '', backward(state, log), i+1)
        history.append(rewards.mean())
    return state, history


def evaluate(state, arm, senders, seed, count=EVAL):
    draws = schedule(seed, count, LENGTH, 0, 2)
    indices = draws[1][:, None] + OFFSETS
    scores = []
    for switch in (False, True):
        rewards, _ = play(state, arm, senders, draws, switch)
        scores.append(rewards[indices, np.arange(count)[:, None]].mean(axis=0))
    np.testing.assert_array_equal(scores[0][:4], scores[1][:4])
    return np.array(scores)
