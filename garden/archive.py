"""Streaming physical replays. No model, private memories or pickle required on read."""
import hashlib
import json
import os
import tempfile
from dataclasses import asdict
from pathlib import Path

from .minds import decide, surviving_memory
from .world import Body, Intent, Rules, Verb, World, step

FORMAT = "garden-physics-1"


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def encode(world):
    return dict(seed=world.seed, tick=world.tick, next_id=world.next_id, rules=asdict(world.rules),
                bodies=[[i, asdict(b)] for i, b in sorted(world.bodies.items())],
                ground=sorted(world.ground.items()), springs=sorted(world.springs),
                walls=sorted(world.walls), marks=sorted(world.marks))


def decode(data):
    bodies = {i: Body(**{**b, "cell": tuple(b["cell"])}) for i, b in data["bodies"]}
    return World(Rules(**data["rules"]), data["seed"], bodies,
                 {tuple(c): n for c, n in data["ground"]},
                 *(frozenset(map(tuple, data[k])) for k in ("springs", "walls", "marks")),
                 tick=data["tick"], next_id=data["next_id"])


def digest(world):
    return hashlib.sha256(canonical(encode(world)).encode()).hexdigest()


def run(world, mind, ticks, path=None, *, controller="unspecified"):
    """Run from blank private state. Publish complete replays without replacing an old one."""
    if ticks < 0:
        raise ValueError("negative ticks")
    memory = {}
    tmp = None
    try:
        if path is not None:
            path = Path(path)
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists():
                raise FileExistsError(path)
            tmp = tempfile.NamedTemporaryFile("w", dir=path.parent, encoding="utf8", delete=False)
            header = dict(format=FORMAT, controller=controller, initial=encode(world), ticks=ticks)
            tmp.write(canonical(header) + "\n")
        for _ in range(ticks):
            actions, updated = decide(world, mind, memory)
            world, events = step(world, actions)
            memory = surviving_memory(updated, world)
            if tmp:
                row = dict(tick=world.tick, intents=[[i, a.verb, a.direction, a.signal]
                           for i, a in sorted(actions.items())], events=asdict(events),
                           state=digest(world))
                tmp.write(canonical(row) + "\n")
        if tmp:
            tmp.write(canonical({"end": digest(world)}) + "\n")
            tmp.flush()
            os.fsync(tmp.fileno())
            tmp.close()
            # Both fail on an existing target. POSIX rename would overwrite it.
            if os.name == "nt":
                os.rename(tmp.name, path)
            else:
                os.link(tmp.name, path)
        return world
    finally:
        if tmp:
            tmp.close()
            Path(tmp.name).unlink(missing_ok=True)


def replay(path):
    with Path(path).open(encoding="utf8") as f:
        header = json.loads(f.readline())
        if header["format"] != FORMAT or header["ticks"] < 0:
            raise ValueError("unsupported replay")
        world = decode(header["initial"])
        for _ in range(header["ticks"]):
            row = json.loads(f.readline())
            actions = {i: Intent(Verb(v), d, s) for i, v, d, s in row["intents"]}
            if len(actions) != len(row["intents"]):
                raise ValueError("duplicate intent")
            world, events = step(world, actions)
            if (row["tick"] != world.tick or row["state"] != digest(world)
                    or row["events"] != json.loads(canonical(asdict(events)))):
                raise ValueError(f"divergence at tick {world.tick}")
        if json.loads(f.readline()) != {"end": digest(world)} or f.readline():
            raise ValueError("invalid replay footer")
        return world
