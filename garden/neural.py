"""Optional PyTorch policy. Training can use forward directly. Inference freezes a copy."""
from copy import deepcopy

import torch
from torch import nn

from .world import Intent, Verb


def encode(view):
    values = [view.energy / 32, view.pack / 2, view.age / 256]
    values.extend(float(view.pulse == n) for n in range(5))
    for cell in (view.here, *view.neighbors):
        values.extend([cell.blocked, cell.food, cell.spring, cell.mark,
                       cell.occupied, cell.carried / 2])
    return values


class Brain(nn.Module):
    def __init__(self, width=128):
        super().__init__()
        self.width = width
        self.memory = nn.GRUCell(8 + 5 * 6, width)
        self.verb = nn.Linear(width, len(Verb))
        self.direction = nn.Linear(width, 4)
        self.speak = nn.Linear(width, 2)
        self.symbol = nn.Linear(width, 4)
        self.value = nn.Linear(width, 1)

    def forward(self, x, state):
        h = self.memory(x, state)
        return (self.verb(h), self.direction(h), self.speak(h),
                self.symbol(h), self.value(h), h)


class FrozenMind:
    def __init__(self, brain: Brain, device="cpu"):
        self.model = deepcopy(brain).to(device).eval().requires_grad_(False)
        self.device = device

    @torch.inference_mode()
    def decide(self, views, memories, rngs):
        x = torch.tensor([encode(v) for v in views], dtype=torch.float32, device=self.device)
        state = torch.stack([x.new_zeros(self.model.width) if m is None else m for m in memories])
        verbs, directions, speak, symbols, _, h = self.model(x, state)
        rows = torch.cat([head.softmax(-1) for head in (verbs, directions, speak, symbols)],
                         dim=1).tolist()
        result = []
        for row, rng, hidden in zip(rows, rngs, h, strict=True):
            def draw(weights):
                return rng.choices(range(len(weights)), weights=weights)[0]
            v, d, talk, mark = split_probabilities(row)
            intent = Intent(Verb(draw(v)), draw(d), 1 + draw(mark) if draw(talk) else 0)
            result.append((intent, hidden.clone()))
        return result


def split_probabilities(row):
    start = len(Verb)
    return row[:start], row[start:start+4], row[start+4:start+6], row[start+6:]
