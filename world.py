import json
import random
from agency import resolve


class World:
    def __init__(self, seed, terrain, ground, capacity):
        self.seed = seed
        self.capacity = capacity
        self.tick = 0
        self.terrain = {tuple(k): v for k, v in terrain.items()}
        self.ground = {tuple(k): v for k, v in ground.items()}
        self.people = {}
        self.history = []
        self._next = 1
        self._rng = random.Random(seed)

    def spawn(self, cell, units=0, parents=()):
        pid = f"p{self._next}"
        self._next += 1
        self.people[pid] = {
            "cell": tuple(cell),
            "units": int(units),
            "born": self.tick,
            "parents": tuple(parents),
            "died": None,
        }
        return pid

    def step(self, actions, deaths=()):
        actions = dict(actions or {})
        living = sorted(pid for pid, p in self.people.items() if p["died"] is None)
        priority = list(living)
        self._rng.shuffle(priority)
        positions = {pid: self.people[pid]["cell"] for pid in living}
        carried = {pid: self.people[pid]["units"] for pid in living}
        before = dict(carried)
        success = {}
        prev = dict(carried)
        for k, pid in enumerate(priority, 1):
            nc, _ = resolve(positions, carried, dict(self.ground), actions, priority[:k], self.capacity)
            success[pid] = nc.get(pid, 0) != prev.get(pid, 0)
            prev = nc
        final_carried, final_ground = resolve(positions, carried, dict(self.ground), actions, priority, self.capacity)
        for pid in living:
            self.people[pid]["units"] = final_carried.get(pid, 0)
        self.ground = dict(final_ground)
        self.tick += 1
        deaths_list = []
        for pid in deaths:
            if pid in living and self.people[pid]["died"] is None:
                deaths_list.append(pid)
                cell = self.people[pid]["cell"]
                if self.people[pid]["units"]:
                    self.ground[cell] = self.ground.get(cell, 0) + self.people[pid]["units"]
                self.people[pid]["units"] = 0
                self.people[pid]["died"] = self.tick
        events = {}
        for pid in living:
            intent = tuple(actions.get(pid, ("wait",)))
            attempted = bool(intent) and intent[0] != "wait"
            events[pid] = {
                "intent": intent,
                "attempted": attempted,
                "success": bool(success.get(pid, False)) if attempted else False,
                "before": before[pid],
                "after": self.people[pid]["units"],
            }
        self.history.append({"tick": self.tick, "priority": list(priority), "deaths": deaths_list, "events": events})

    def dump(self):
        version, state, gauss = self._rng.getstate()
        data = {
            "seed": self.seed,
            "capacity": self.capacity,
            "tick": self.tick,
            "next_id": self._next,
            "rng": [version, list(state), gauss],
            "terrain": [[list(k), v] for k, v in sorted(self.terrain.items())],
            "ground": [[list(k), v] for k, v in sorted(self.ground.items())],
            "people": {
                pid: {"cell": list(p["cell"]), "units": p["units"], "born": p["born"], "parents": list(p["parents"]), "died": p["died"]}
                for pid, p in self.people.items()
            },
            "history": self.history,
        }
        return json.dumps(data, sort_keys=True, separators=(",", ":"))

    @classmethod
    def load(cls, text):
        d = json.loads(text)
        w = cls.__new__(cls)
        w.seed = d["seed"]
        w.capacity = d["capacity"]
        w.tick = d["tick"]
        w._next = d["next_id"]
        w.terrain = {tuple(k): v for k, v in d["terrain"]}
        w.ground = {tuple(k): v for k, v in d["ground"]}
        w.people = {
            pid: {"cell": tuple(p["cell"]), "units": p["units"], "born": p["born"], "parents": tuple(p["parents"]), "died": p["died"]}
            for pid, p in d["people"].items()
        }
        w.history = [
            {
                "tick": h["tick"],
                "priority": list(h["priority"]),
                "deaths": list(h["deaths"]),
                "events": {
                    pid: {"intent": tuple(e["intent"]), "attempted": e["attempted"], "success": e["success"], "before": e["before"], "after": e["after"]}
                    for pid, e in h["events"].items()
                },
            }
            for h in d["history"]
        ]
        w._rng = random.Random()
        version, state, gauss = d["rng"]
        w._rng.setstate((version, tuple(state), gauss))
        return w

    def fork(self):
        return type(self).load(self.dump())
