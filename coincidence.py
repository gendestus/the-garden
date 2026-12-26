"""G001-C. Conditional randomization of button labels within each population."""
import csv

import numpy as np

DRAWS = 20_000
SEED = 2603
NAMES = ('minimum', 'maximum', 'mean', 'population_sd')


def permutation_test(pairs, draws=DRAWS):
    n = len(pairs)
    sender, receiver = map(np.stack, zip(*pairs))
    mask = ~np.eye(n, dtype=bool)

    def matrix(a, b):
        return a @ b.swapaxes(-1, -2) / 4

    def stats(z):
        off = z[..., mask]
        return np.stack([off.min(-1), off.max(-1), off.mean(-1), off.std(-1)], -1)

    observed = matrix(sender.reshape(n, 32), receiver.transpose(0, 2, 1).reshape(n, 32))
    gen = np.random.Generator(np.random.PCG64(SEED))
    blocks = []
    for start in range(0, draws, 100):
        size = min(100, draws-start)
        # One permutation per population, shared by its two roles.
        idx = gen.permuted(np.broadcast_to(np.arange(8), (size, n, 8)), axis=2)
        a = np.take_along_axis(sender[None], idx[:, :, None, :], axis=3)
        b = np.take_along_axis(receiver[None], idx[:, :, :, None], axis=2)
        z = matrix(a.reshape(size, n, 32), b.transpose(0, 1, 3, 2).reshape(size, n, 32))
        np.testing.assert_allclose(z.diagonal(axis1=1, axis2=2),
                                   np.tile(observed.diagonal(), (size, 1)), rtol=0, atol=1e-12)
        blocks.append(stats(z))
    return stats(observed), np.concatenate(blocks)


def generate(pairs, out):
    obs, sims = permutation_test(pairs)
    with (out/'permutations.csv').open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['draw', *NAMES])
        writer.writerows((i, *row) for i, row in enumerate(sims, 1))
    stats = {}
    for name, value, col in zip(NAMES, obs, sims.T):
        stats[name] = dict(observed=float(value), quantiles_025_50_975=np.quantile(
            col, [.025, .5, .975]).tolist(), at_least=int((col >= value).sum()),
            at_most=int((col <= value).sum()))
    high, low = stats['maximum']['at_least'], stats['minimum']['at_most']
    note = f"""# The Garden · Field Note 05
## How lucky were the strangers?

Of all 552 introductions in the last experiment, the best pair found food with an expected accuracy of {obs[1]:.2%}. I was tempted to tell a story about those two. Then I remembered how many introductions it took to find them.

Imagine peeling the labels off all eight buttons in one room and sticking them back on in a random order. Give both residents the new key. Their conversations work exactly as before. Now do the same thing independently in every room.

I tried {DRAWS:,} such arrangements. Every time, I checked that the original partners kept their scores. Then I searched all the unfamiliar partnerships again, just as I had the first time.

In {high:,} arrangements ({high/DRAWS:.2%}), the best strangers matched or beat the original high score. In {low:,} ({low/DRAWS:.2%}), the worst strangers scored as low as the original minimum of {obs[0]:.4%} or lower.

Both extremes are quite plausible under random labeling. This exercise keeps the way each pair divides up its buttons intact. It leaves open whether the learning algorithm favors particular ways of dividing them.

So far, every visitor has been frozen in time. What happens when one gets to learn?

*Exploratory follow-up. The extremes were already known when I designed this check. [Draws](permutations.csv) · [Summary](summary.json). Draft prepared with ChatGPT.*
"""
    (out/'field-note-05.md').write_text(note, encoding='utf8')
    return dict(draws=DRAWS, seed=SEED, statistics=stats)
