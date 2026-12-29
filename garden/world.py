"""Small reference engine. All decisions refer to one immutable start-of-tick view."""
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import dataclass, replace
from enum import IntEnum
from random import Random
from types import MappingProxyType

Cell = tuple[int, int]
DIRECTIONS = ((0, -1), (1, 0), (0, 1), (-1, 0))  # north, east, south, west


def adjacent(cell: Cell, direction: int) -> Cell:
    dx, dy = DIRECTIONS[direction]
    return cell[0] + dx, cell[1] + dy


class Verb(IntEnum):
    WAIT = 0
    TAKE = 1
    DROP = 2
    EAT = 3
    MOVE = 4
    GIVE = 5
    BUD = 6
    MARK = 7
    ERASE = 8


@dataclass(frozen=True)
class Intent:
    verb: Verb = Verb.WAIT
    direction: int = 0
    signal: int = 0  # 0 is silence

    def __post_init__(self):
        if not isinstance(self.verb, Verb):
            raise ValueError("unknown verb")
        if type(self.direction) is not int or self.direction not in range(4):
            raise ValueError("invalid direction")
        if type(self.signal) is not int or self.signal not in range(5):
            raise ValueError("invalid signal")


@dataclass(frozen=True)
class Body:
    cell: Cell
    energy: int = 32
    pack: int = 1
    age: int = 0
    heard: int = 0


@dataclass(frozen=True)
class Rules:
    side: int = 32
    capacity: int = 24
    lifespan: int = 256
    refill: int = 8
    sound_range: int = 2
    signal_cost: int = 1

    def __post_init__(self):
        if min(self.side, self.capacity, self.lifespan, self.refill) < 1:
            raise ValueError("nonpositive world limit")
        if min(self.signal_cost, self.sound_range) < 0:
            raise ValueError("negative sound setting")


@dataclass(frozen=True)
class World:
    rules: Rules
    seed: int
    bodies: Mapping[int, Body]
    ground: Mapping[Cell, int]
    springs: frozenset[Cell] = frozenset()
    walls: frozenset[Cell] = frozenset()
    marks: frozenset[Cell] = frozenset()
    tick: int = 0
    next_id: int = 1

    def open(self, c: Cell) -> bool:
        return all(0 <= v < self.rules.side for v in c) and c not in self.walls

    def __post_init__(self):
        object.__setattr__(self, "bodies", MappingProxyType(dict(self.bodies)))
        object.__setattr__(self, "ground", MappingProxyType(dict(self.ground)))
        for key in ("springs", "walls", "marks"):
            object.__setattr__(self, key, frozenset(getattr(self, key)))
        if self.tick < 0 or self.next_id <= max(self.bodies, default=0):
            raise ValueError("invalid clock or identity allocator")
        if len(self.bodies) > self.rules.capacity:
            raise ValueError("population exceeds capacity")
        places = set()
        for i, b in self.bodies.items():
            if i <= 0 or b.cell in places or not self.open(b.cell):
                raise ValueError("invalid body location or identity")
            if (b.energy < 1 or b.pack not in range(3) or b.heard not in range(5)
                    or not 0 <= b.age < self.rules.lifespan):
                raise ValueError("invalid live body")
            places.add(b.cell)
        if any(v <= 0 or not self.open(c) for c, v in self.ground.items()):
            raise ValueError("invalid food")
        if any(not self.open(c) for c in self.springs | self.marks):
            raise ValueError("inaccessible spring or mark")


def found(seed: int, founders=12, springs=64, rules=Rules()) -> World:
    rng = Random(f"terrain/{seed}")
    cells = [(x, y) for y in range(rules.side) for x in range(rules.side)]
    sources = frozenset(rng.sample(cells, springs))
    bodies = {i: Body(c) for i, c in enumerate(rng.sample(cells, founders), 1)}
    return World(rules, seed, bodies, dict.fromkeys(sources, 1), sources,
                 next_id=founders + 1)


@dataclass(frozen=True)
class Events:
    births: dict[int, int]  # child -> parent, never part of the observation
    deaths: tuple[int, ...]
    succeeded: tuple[int, ...]
    deposits: tuple[tuple[Cell, int, str], ...]  # sealed provenance


def step(world: World, actions: dict[int, Intent]) -> tuple[World, Events]:
    """Compute a new state without modifying the old one. Failed attempts still cost time."""
    old, rules = world.bodies, world.rules
    if actions.keys() != old.keys() or not all(isinstance(a, Intent) for a in actions.values()):
        raise ValueError("expected one intent per living identity")
    # A stable per-body draw keeps unrelated contests coupled across branches.
    order = sorted(old, key=lambda i: (
        Random(f"priority/{world.seed}/{world.tick}/{i}").getrandbits(64), i))
    occupied = {b.cell: i for i, b in old.items()}
    reserved = set(occupied)
    incoming = Counter()
    ground = Counter(world.ground)
    marks = set(world.marks)
    children, births, locations, costs = {}, {}, {}, {}
    success, deposits, deaths = [], [], []
    next_id = world.next_id

    # Inventory space, available cells and birth capacity all use starting resources.
    for i in order:
        b, a = old[i], actions[i]
        v = a.verb
        dest = adjacent(b.cell, a.direction)
        other = occupied.get(dest)
        locations[i] = b.cell
        costs[i] = 1 + rules.signal_cost * bool(a.signal)
        if v == Verb.TAKE and ground[b.cell] and b.pack + incoming[i] < 2:
            incoming[i] += 1
            ground[b.cell] -= 1
        elif v == Verb.GIVE and b.pack and other and old[other].pack + incoming[other] < 2:
            incoming[other] += 1
        elif v == Verb.DROP and b.pack:
            ground[b.cell] += 1
            deposits.append((b.cell, 1, "drop"))
        elif v == Verb.EAT and b.pack:
            costs[i] -= 8
        elif v in (Verb.MOVE, Verb.BUD) and dest not in reserved and world.open(dest):
            if v == Verb.BUD:
                if b.energy < 16 or len(old) + len(children) >= rules.capacity:
                    continue
                children[next_id] = Body(dest, energy=8, pack=0)
                births[next_id] = i
                next_id += 1
                costs[i] += 8
            else:
                locations[i] = dest
            reserved.add(dest)
        elif v == Verb.MARK and b.cell not in marks:
            marks.add(b.cell)
        elif v == Verb.ERASE and b.cell in marks:
            marks.remove(b.cell)
        else:
            continue
        success.append(i)

    # Sound crosses walls. Distances use starting positions. Colliding pulses erase.
    heard = defaultdict(list)
    for i in order:
        if actions[i].signal:
            x, y = old[i].cell
            for j, b in old.items():
                if i != j and abs(x-b.cell[0]) + abs(y-b.cell[1]) <= rules.sound_range:
                    heard[j].append(actions[i].signal)

    bodies = children.copy()
    for i in order:
        b = old[i]
        spent = i in success and actions[i].verb in (Verb.DROP, Verb.EAT, Verb.GIVE)
        pack = b.pack + incoming[i] - spent
        energy = b.energy - costs[i]
        if energy <= 0 or b.age + 1 >= rules.lifespan:
            deaths.append(i)
            if pack:
                ground[locations[i]] += pack
                deposits.append((locations[i], pack, "death"))
        else:
            pulse = heard[i][0] if len(heard[i]) == 1 else 0
            bodies[i] = Body(locations[i], energy, pack, b.age + 1, pulse)

    tick = world.tick + 1
    if tick % rules.refill == 0:
        for c in world.springs:
            if not ground[c]:
                ground[c] = 1
    updated = replace(world, tick=tick, bodies=bodies, next_id=next_id,
                      ground=dict(+ground), marks=frozenset(marks))
    return updated, Events(births, tuple(deaths), tuple(success), tuple(deposits))
