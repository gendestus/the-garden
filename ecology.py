import json
from world import World


class Ecology:
    def __init__(self, seed, terrain, ground, capacity):
        self.world = World(seed, terrain, ground, capacity)
        self.energy = {}

    def spawn(self, cell, energy, units=0):
        pid = self.world.spawn(cell, units=units)
        self.energy[pid] = int(energy)
        return pid

    def step(self, actions):
        actions = dict(actions or {})
        original = [pid for pid, p in self.world.people.items() if p["died"] is None]
        start_pos = {pid: self.world.people[pid]["cell"] for pid in original}
        start_carried = {pid: self.world.people[pid]["units"] for pid in original}
        start_energy = {pid: self.energy[pid] for pid in original}
        vacant = set(self.world.terrain) - set(start_pos.values())
        a001 = {}
        actual = {}
        for pid in original:
            act = tuple(actions.get(pid, ("wait",)))
            actual[pid] = act
            a001[pid] = act if act and act[0] in ("give", "take", "drop", "wait") else ("wait",)
        self.world.step(a001)
        hist = self.world.history[-1]
        priority = list(hist["priority"])
        success = {pid: hist["events"][pid]["success"] for pid in original}
        claimed = set()
        births = []
        for pid in priority:
            act = actual.get(pid, ("wait",))
            if not act or act[0] not in ("eat", "move", "bud"):
                continue
            if act[0] == "eat":
                if start_carried.get(pid, 0) > 0 and self.world.people[pid]["units"] > 0:
                    self.world.people[pid]["units"] -= 1
                    self.energy[pid] += 8
                    success[pid] = True
            else:
                if len(act) < 3:
                    continue
                dx, dy = act[1], act[2]
                if abs(dx) + abs(dy) != 1:
                    continue
                target = (start_pos[pid][0] + dx, start_pos[pid][1] + dy)
                if target not in vacant or target in claimed:
                    continue
                if act[0] == "move":
                    self.world.people[pid]["cell"] = target
                    claimed.add(target)
                    success[pid] = True
                elif start_energy.get(pid, 0) >= 16:
                    child = self.world.spawn(target, units=0, parents=(pid,))
                    self.energy[child] = 8
                    self.energy[pid] -= 8
                    claimed.add(target)
                    births.append(child)
                    success[pid] = True
        deaths = []
        for pid in priority:
            self.energy[pid] -= 1
            if self.energy[pid] <= 0:
                self.energy[pid] = 0
                p = self.world.people[pid]
                if p["units"]:
                    self.world.ground[p["cell"]] = self.world.ground.get(p["cell"], 0) + p["units"]
                    p["units"] = 0
                p["died"] = self.world.tick
                deaths.append(pid)
        hist["deaths"] = deaths
        hist["births"] = births
        for pid in original:
            ev = hist["events"][pid]
            ev["intent"] = actual[pid]
            ev["attempted"] = bool(actual[pid]) and actual[pid][0] != "wait"
            ev["success"] = bool(success.get(pid, False))
            ev["after"] = self.world.people[pid]["units"]
            ev["energy_before"] = start_energy[pid]
            ev["energy_after"] = self.energy[pid]

    def dump(self):
        extra = []
        for h in self.world.history:
            extra.append({
                "births": list(h.get("births", [])),
                "energy": {pid: [ev["energy_before"], ev["energy_after"]] for pid, ev in h["events"].items() if "energy_before" in ev},
            })
        return json.dumps({"world": self.world.dump(), "energy": self.energy, "extra": extra}, sort_keys=True, separators=(",", ":"))

    @classmethod
    def load(cls, text):
        d = json.loads(text)
        obj = cls.__new__(cls)
        obj.world = World.load(d["world"])
        obj.energy = {k: int(v) for k, v in d["energy"].items()}
        for h, ex in zip(obj.world.history, d.get("extra", [])):
            h["births"] = list(ex.get("births", []))
            for pid, (b, a) in ex.get("energy", {}).items():
                if pid in h["events"]:
                    h["events"][pid]["energy_before"] = b
                    h["events"][pid]["energy_after"] = a
        return obj

    def fork(self):
        return type(self).load(self.dump())
