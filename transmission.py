import random

from first_populations import alive, founders

VERBS = ("wait", "take", "drop", "eat", "move", "give", "bud")


def redraw(c, births, rng):
    for birth_id in births:
        c.genes[birth_id] = {
            verb: [rng.uniform(-1, 1) for _ in range(8)] for verb in VERBS
        }


def run(seed, mode, limit=256):
    if mode not in ("inherit", "redraw"):
        raise ValueError(f"unknown mode: {mode!r}")
    c = founders(seed)
    rng = random.Random(seed + 30000)
    decisions = 0
    total_births = 0
    first_birth = None
    while c.eco.world.tick < limit:
        living = alive(c)
        if not living:
            break
        decisions += len(living)
        c.step()
        births = c.eco.world.history[-1].get("births", [])
        total_births += len(births)
        if first_birth is None and births:
            first_birth = c.eco.world.tick
        if mode == "redraw":
            redraw(c, births, rng)
    return {
        "seed": seed,
        "mode": mode,
        "stop": c.eco.world.tick,
        "alive": len(alive(c)),
        "decisions": decisions,
        "births": total_births,
        "first_birth": first_birth,
    }
