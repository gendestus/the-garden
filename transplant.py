import copy
from first_populations import alive, founders


def plant(seed, genome):
    colony = founders(seed)
    if genome is not None:
        colony.genes["p1"] = copy.deepcopy(genome)
    return colony


def observe(seed, genome, limit=256):
    colony = plant(seed, genome)
    family = {"p1"}
    lineage_ticks = 0
    descendants = 0
    while colony.eco.world.tick < limit and alive(colony):
        lineage_ticks += len(set(alive(colony).values()) & family)
        colony.step()
        if colony.eco.world.history:
            for newborn in colony.eco.world.history[-1]["births"]:
                parents = colony.eco.world.people[newborn]["parents"]
                if parents and parents[0] in family and newborn not in family:
                    family.add(newborn)
                    descendants += 1
    return {
        "seed": seed,
        "stop": colony.eco.world.tick,
        "alive": len(alive(colony)),
        "lineage_ticks": lineage_ticks,
        "descendants": descendants,
        "remaining": len(set(alive(colony).values()) & family),
    }
