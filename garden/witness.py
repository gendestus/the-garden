"""Arranged transmission assay. Scores are external to all resident decisions."""
from dataclasses import asdict, dataclass, replace
from random import Random

from .minds import Mind, decide, surviving_memory
from .world import Body, Intent, Rules, Verb, World, adjacent, step

EAST, WEST = 1, 3
CONTACT, DELAY, DEADLINE = 16, 32, 64
FORK = (3, 3)
WITNESS = (3, 1)


class Control:
    """Scripted positive control. The imposed two-symbol code is deliberately trivial."""
    def __init__(self, remember=True):
        self.remember = remember

    def decide(self, views, memories, rngs):
        result = []
        for view, last in zip(views, memories, strict=True):
            pulse = 1 if view.neighbors[EAST].food else 2 if view.neighbors[WEST].food else 0
            remembered = view.pulse or (last if self.remember else None)
            direction = EAST if remembered == 1 else WEST
            result.append((Intent(Verb.MOVE, direction, pulse), remembered))
        return result


def chamber(seed: int, side: int) -> World:
    if side not in (EAST, WEST):
        raise ValueError("expected east or west")
    rules = Rules(side=7, capacity=2, lifespan=160)
    bodies = {1: Body(WITNESS, 64, 0, rules.lifespan - CONTACT), 2: Body(FORK, 128, 0)}
    cue = adjacent(WITNESS, side)
    source = adjacent(adjacent(FORK, side), side)
    walls = frozenset((x, y) for y in (2, 4) for x in range(7))
    walls |= {adjacent(FORK, d) for d in (EAST, WEST)}
    return World(rules, seed, bodies, {cue: 1, source: 1}, frozenset({source}), walls,
                 next_id=3)


def broadcast(seed, side, mind: Mind):
    """Record the sender's whole stream. No feedback from the newcomer."""
    world = chamber(seed, side)
    memory, stream = {}, []
    for _ in range(CONTACT):
        acts, memory = decide(world, mind, memory)
        # The sender can only vocalize. The recipient cannot change the chamber.
        world, _ = step(world, {1: Intent(signal=acts[1].signal), 2: Intent()})
        memory = surviving_memory(memory, world)
        stream.append(world.bodies[2].heard)
    if 1 in world.bodies or 1 in memory:
        raise RuntimeError("witness survived contact")
    return tuple(stream)


def receive(seed, side, mind: Mind, stream):
    """Intervene at the receiver's ear. Replay exposure with fresh private memory."""
    if len(stream) != CONTACT:
        raise ValueError("expected complete contact stream")
    world = chamber(seed, side)
    memory = {}
    # Only the listener is evaluated here. The witness follows its fixed death schedule.
    for t in range(CONTACT + 1 + DELAY):
        if 1 <= t <= CONTACT:
            listener = replace(world.bodies[2], heard=stream[t-1])
            world = replace(world, bodies={**world.bodies, 2: listener})
        listener_only = replace(world, bodies={2: world.bodies[2]})
        _, memory = decide(listener_only, mind, memory)
        world, _ = step(world, dict.fromkeys(world.bodies, Intent()))
    if 1 in world.bodies:
        raise RuntimeError("witness alive at decision")
    world = replace(world, walls=world.walls - {adjacent(FORK, d) for d in (EAST, WEST)})
    for _ in range(DEADLINE):
        actions, memory = decide(world, mind, memory)
        world, _ = step(world, actions)
        if 2 not in world.bodies:
            break
        if world.bodies[2].cell != FORK:
            return actions[2].direction
    return None


@dataclass(frozen=True)
class Trial:
    pair: int
    side: int
    condition: str
    choice: int | None


def assay(mind: Mind, pairs=4, seed=0):
    """Opposite targets share sampling keys. Donors use independent seeds and sides."""
    if pairs < 1:
        raise ValueError("pairs must be positive")
    rng = Random(f"trial-plan/{seed}")
    trials = []
    for pair in range(pairs):
        key = rng.getrandbits(64)
        streams = {d: broadcast(key, d, mind) for d in (EAST, WEST)}
        donor = broadcast(rng.getrandbits(64), rng.choice((EAST, WEST)), mind)
        for side in (EAST, WEST):
            arms = {"intact": streams[side], "muted": (0,) * CONTACT,
                    "independent": donor, "opposite": streams[4-side]}
            for name, stream in arms.items():
                trials.append(Trial(pair, side, name, receive(key, side, mind, stream)))
    return trials


def report(trials):
    results = {}
    for name in sorted({r.condition for r in trials}):
        rows = [r for r in trials if r.condition == name]
        results[name] = dict(total=len(rows), correct=sum(r.choice == r.side for r in rows),
                             nonchoices=sum(r.choice is None for r in rows))
    return {"arms": results, "trials": [asdict(r) for r in trials]}
