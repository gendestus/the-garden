"""The controller boundary. No map, stable identity or evaluator fields cross it."""
from dataclasses import dataclass
from random import Random
from typing import Protocol

from .world import Body, Intent, Verb, World, adjacent


@dataclass(frozen=True)
class Tile:
    blocked: bool
    food: bool
    spring: bool
    mark: bool
    occupied: bool
    carried: int


@dataclass(frozen=True)
class Observation:
    energy: int
    pack: int
    age: int
    pulse: int
    here: Tile
    neighbors: tuple[Tile, ...]  # N E S W, no global coordinates


def observe(world: World, body: Body) -> Observation:
    others = {b.cell: b for b in world.bodies.values() if b.cell != body.cell}

    def tile(c):
        return Tile(not world.open(c), c in world.ground, c in world.springs,
                    c in world.marks, c in others, others[c].pack if c in others else 0)

    neighbors = tuple(tile(adjacent(body.cell, d)) for d in range(4))
    return Observation(body.energy, body.pack, body.age, body.heard, tile(body.cell), neighbors)


class Mind(Protocol):
    def decide(self, views: list[Observation], memories: list, rngs: list[Random]) -> list:
        """Return one (intent, next private state) pair per row. None means newborn."""
        ...


class Forager:
    """Scripted reachability control. No speech, sharing or private memory."""
    def decide(self, views, memories, rngs):
        return [(self.choose(view, rng), None) for view, rng in zip(views, rngs, strict=True)]

    def choose(self, view, rng):
        free = [i for i, c in enumerate(view.neighbors) if not c.blocked and not c.occupied]
        if view.energy >= 40 and free:
            return Intent(Verb.BUD, rng.choice(free))
        if view.pack:
            return Intent(Verb.EAT)
        if view.here.food:
            return Intent(Verb.TAKE)
        if free:
            food = [i for i in free if view.neighbors[i].food]
            return Intent(Verb.MOVE, rng.choice(food or free))
        return Intent()


def decide(world: World, mind: Mind, private: dict):
    ids = sorted(world.bodies)
    if not ids:
        return {}, {}
    views = [observe(world, world.bodies[i]) for i in ids]
    memories = [private.get(i) for i in ids]
    rngs = [Random(f"sampling/{world.seed}/{world.tick}/{i}") for i in ids]
    pairs = mind.decide(views, memories, rngs)
    actions, updated = {}, {}
    for i, (action, memory) in zip(ids, pairs, strict=True):
        actions[i], updated[i] = action, memory
    return actions, updated


def surviving_memory(updated: dict, after: World) -> dict:
    # Never copy the parent's state. Lifetime identities are never recycled.
    return {i: updated[i] for i in after.bodies if i in updated}
