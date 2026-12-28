import copy
import json
import math
import random

from ecology import Ecology

_VERBS = ("wait", "take", "drop", "eat", "move", "give", "bud")
_OFFSETS = ((1, 0), (0, 1), (-1, 0), (0, -1))


class Colony:
    def __init__(self, ecology, seed):
        self.eco = ecology
        self.seed = seed
        self._rng = random.Random(seed)
        self.genes = {}
        living = sorted(
            pid for pid, person in self.eco.world.people.items() if person["died"] is None
        )
        for pid in living:
            self.genes[pid] = {
                verb: [self._rng.uniform(-1, 1) for _ in range(8)] for verb in _VERBS
            }

    def _features(self, pid, target, neighbor_id):
        world = self.eco.world
        current = world.people[pid]["cell"]
        if neighbor_id is None:
            neighbor_occupied = 0
            neighbor_inventory = 0
        else:
            neighbor_occupied = 1
            neighbor_inventory = world.people[neighbor_id]["units"] / world.capacity
        return [
            1,
            self.eco.energy[pid] / 16,
            world.people[pid]["units"] / world.capacity,
            1 if world.ground.get(current, 0) > 0 else 0,
            1 if world.ground.get(target, 0) > 0 else 0,
            neighbor_occupied,
            neighbor_inventory,
            1 if world.terrain.get(target) == "spring" else 0,
        ]

    def choose(self, pid):
        world = self.eco.world
        current = world.people[pid]["cell"]
        occupancy = {}
        for other in sorted(world.people):
            if world.people[other]["died"] is None:
                occupancy.setdefault(world.people[other]["cell"], other)
        candidates = []
        for verb in ("wait", "take", "drop", "eat"):
            candidates.append(((verb,), verb, self._features(pid, current, None)))
        for dx, dy in _OFFSETS:
            target = (current[0] + dx, current[1] + dy)
            if target not in world.terrain:
                continue
            neighbor_id = occupancy.get(target)
            if neighbor_id is not None and neighbor_id != pid:
                candidates.append(
                    (("give", neighbor_id), "give", self._features(pid, target, neighbor_id))
                )
            else:
                candidates.append(
                    (("move", dx, dy), "move", self._features(pid, target, None))
                )
                candidates.append(
                    (("bud", dx, dy), "bud", self._features(pid, target, None))
                )
        scores = [
            sum(weight * feature for weight, feature in zip(self.genes[pid][verb], features))
            for _, verb, features in candidates
        ]
        maximum = max(scores)
        weights = [math.exp(score - maximum) for score in scores]
        return self._rng.choices([action for action, _, _ in candidates], weights=weights, k=1)[0]

    def step(self):
        living = sorted(
            pid for pid, person in self.eco.world.people.items() if person["died"] is None
        )
        actions = {pid: self.choose(pid) for pid in living}
        self.eco.step(actions)
        history = self.eco.world.history[-1]
        for child in history.get("births", []):
            parent = self.eco.world.people[child]["parents"][0]
            genome = copy.deepcopy(self.genes[parent])
            for verb in _VERBS:
                for index in range(8):
                    genome[verb][index] += self._rng.gauss(0, 0.1)
            self.genes[child] = genome
        grown = 0
        if self.eco.world.tick % 8 == 0:
            for cell in sorted(self.eco.world.terrain):
                if self.eco.world.terrain[cell] == "spring" and self.eco.world.ground.get(cell, 0) == 0:
                    self.eco.world.ground[cell] = self.eco.world.ground.get(cell, 0) + 1
                    grown += 1
        history["grown"] = grown

    def dump(self):
        version, state, gauss = self._rng.getstate()
        data = {
            "eco": self.eco.dump(),
            "seed": self.seed,
            "rng": [version, list(state), gauss],
            "genes": self.genes,
            "grown": [entry.get("grown", 0) for entry in self.eco.world.history],
        }
        return json.dumps(data, sort_keys=True, separators=(",", ":"))

    @classmethod
    def load(cls, text):
        data = json.loads(text)
        obj = cls.__new__(cls)
        obj.eco = Ecology.load(data["eco"])
        obj.seed = data["seed"]
        obj._rng = random.Random()
        version, state, gauss = data["rng"]
        obj._rng.setstate((version, tuple(state), gauss))
        obj.genes = {
            pid: {verb: list(data["genes"][pid][verb]) for verb in _VERBS}
            for pid in data["genes"]
        }
        for entry, grown in zip(obj.eco.world.history, data.get("grown", [])):
            entry["grown"] = int(grown)
        return obj

    def fork(self):
        return type(self).load(self.dump())
