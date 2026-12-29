"""Eight hidden ReLUs shared across candidates, one readout per verb."""
import numpy as np
from .batch import Batch, initial, MENU


class Nonlinear(Batch):
    def score(self, f):
        g = self.s["genes"][:, :, 0]
        hidden = g[..., :64].reshape(self.b, -1, 8, 8)
        heads = g[..., 64:].reshape(self.b, -1, 7, 9)
        # Collapse the three resident-only inputs before expanding over targets.
        base = hidden[..., 0, :]
        for j in range(3):
            base = base + f[j] * hidden[..., j+1, :]
        z = base[:, :, None, :].copy()
        for j in range(3, 7):
            z = z + f[j][..., None] * hidden[:, :, None, j+1, :]
        np.maximum(z, 0, out=z)
        out = heads[:, :, self.menu]
        return out[..., 0] + np.einsum("...i,...i->...", z, out[..., 1:])


def witness():
    """A constructed test genome, never used as a founder or training target."""
    state = initial([95001])
    state["genes"] = np.zeros((1, 96, 1, 127))
    engine = Nonlinear(state)
    g = engine.s["genes"][0, 0, 0]
    h = g[:64].reshape(8, 8)
    # Two hinges on inventory form a peak at one unit.
    h[0, :2], h[2, :2] = [-.5, .5], [1, -1]
    heads = g[64:].reshape(7, 9)
    heads[4, 0] = 1
    heads[3, :3] = [2, -4, -4]
    choices = []
    for energy, pack in [(15, 0), (16, 1), (17, 2)]:
        features = [np.zeros((1, 96, len(MENU))) for _ in range(7)]
        features[0] = np.full((1, 96, 1), energy/16)
        features[1] = np.full((1, 96, 1), pack/2)
        features[2] = np.zeros_like(features[1])
        scores = engine.score(features)[0, 0]
        choices.append(int(scores[[0, 1, 2, 3, 4, 6, 8, 11, 14]].argmax()))
    if choices != [4, 3, 4]:
        raise RuntimeError("Three-state preference test failed")
    return choices
