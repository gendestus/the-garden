"""Optional differential check against an external, unmodified V1 checkout."""
import sys
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from garden.world import Body, Intent, Rules, Verb, World, step

if len(sys.argv) != 2 or not (Path(sys.argv[1]) / "garden_agency/batch.py").is_file():
    raise SystemExit("Usage: python tools/compare_v1.py PATH_TO_V1_CHECKOUT")
sys.path.insert(0, sys.argv[1])
from garden_agency.batch import Batch, N, initial


def cell(index):
    y, x = divmod(int(index), 32)
    return x, y


def verify(seed):
    engine = Batch(initial([seed]))
    state = engine.s
    sources = frozenset(map(cell, np.flatnonzero(state["spring"][0])))
    ids = state["identity"][0]
    bodies = {int(i): Body(cell(pos)) for i, pos in zip(ids, state["pos"][0]) if i}
    world = World(Rules(capacity=N, lifespan=1000), seed, bodies,
                  dict.fromkeys(sources, 1), sources, next_id=65)
    rng = Random(seed)
    for t in range(64):
        slots = {int(i): j for j, i in enumerate(engine.s["identity"][0])
                 if engine.s["energy"][0, j] > 0}
        actions = {i: Intent(Verb(rng.randrange(7)), rng.randrange(4)) for i in slots}
        order = sorted(slots, key=lambda i: (
            Random(f"priority/{seed}/{t}/{i}").getrandbits(64), i))
        rank = np.zeros((1, N), int)
        forced = np.zeros_like(rank)
        for n, i in enumerate(order):
            a = actions[i]
            rank[0, slots[i]] = n
            d = (2, 1, 0, 3)[a.direction]  # V1 uses south, east, north, west
            forced[0, slots[i]] = int(a.verb) + (3*d if a.verb >= Verb.MOVE else 0)
        empty = sorted(set(range(N)) - set(slots.values()))
        rank[0, empty] = np.arange(len(slots), N)
        noise = rank, np.zeros((1, N)), np.zeros((1, N, 7, 8))
        _, success, died, child, parent = engine.step(noise, forced)
        world, events = step(world, actions)
        s = engine.s
        assert {i for i, j in slots.items() if success[0, j]} == set(events.succeeded)
        assert {i for i, j in slots.items() if died[0, j]} == set(events.deaths)
        assert {int(s["identity"][0,j]): int(parent[0,j])
                for j in np.flatnonzero(child[0])} == events.births
        assert {int(s["identity"][0,j]): (cell(s["pos"][0,j]),
                int(s["energy"][0,j]), int(s["pack"][0,j]))
                for j in np.flatnonzero(s["energy"][0])} == {
                    i: (b.cell, b.energy, b.pack) for i, b in world.bodies.items()}
        assert {cell(j): int(s["ground"][0,j])
                for j in np.flatnonzero(s["ground"][0])} == world.ground


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Checks require Python without -O")
    for seed in range(8):
        verify(seed)
    print("Shared physics agreed for 8 worlds x 64 ticks.")
