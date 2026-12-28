import unittest
from ecology import Ecology


class TestEcology(unittest.TestCase):
    def test_energy_ledger_eat(self):
        e = Ecology(1, {(0, 0): "grass"}, {}, 3)
        pid = e.spawn((0, 0), 10, units=1)
        e.step({pid: ("eat",)})
        self.assertEqual(e.energy[pid], 17)
        self.assertEqual(e.world.people[pid]["units"], 0)
        ev = e.world.history[-1]["events"][pid]
        self.assertEqual((ev["energy_before"], ev["energy_after"], ev["success"], ev["intent"]), (10, 17, True, ("eat",)))

    def test_gift_cannot_fund_eat(self):
        e = Ecology(1, {(0, 0): "g", (1, 0): "g"}, {}, 3)
        a = e.spawn((0, 0), 10, units=1)
        b = e.spawn((1, 0), 10, units=0)
        e.step({a: ("give", b), b: ("eat",)})
        self.assertEqual(e.world.people[b]["units"], 1)
        self.assertEqual(e.energy[b], 9)
        self.assertFalse(e.world.history[-1]["events"][b]["success"])

    def test_movement_contention(self):
        e = Ecology(2, {(0, 0): "g", (1, 0): "g", (2, 0): "g"}, {}, 3)
        a = e.spawn((0, 0), 10)
        b = e.spawn((2, 0), 10)
        e.step({a: ("move", 1, 0), b: ("move", -1, 0)})
        winner = e.world.history[-1]["priority"][0]
        loser = b if winner == a else a
        self.assertEqual(e.world.people[winner]["cell"], (1, 0))
        self.assertEqual(e.world.people[loser]["cell"], (0, 0) if loser == a else (2, 0))
        self.assertTrue(e.world.history[-1]["events"][winner]["success"])
        self.assertFalse(e.world.history[-1]["events"][loser]["success"])

    def test_death(self):
        e = Ecology(1, {(0, 0): "g"}, {}, 3)
        pid = e.spawn((0, 0), 1, units=2)
        e.step({pid: ("wait",)})
        self.assertEqual(e.energy[pid], 0)
        self.assertEqual(e.world.people[pid]["died"], 1)
        self.assertEqual(e.world.people[pid]["units"], 0)
        self.assertEqual(e.world.ground, {(0, 0): 2})
        self.assertEqual(e.world.history[-1]["deaths"], [pid])
        self.assertEqual(e.world.history[-1]["events"][pid]["after"], 0)

    def test_birth_and_insufficient_energy(self):
        e = Ecology(1, {(0, 0): "g", (1, 0): "g"}, {}, 3)
        pid = e.spawn((0, 0), 20)
        e.step({pid: ("bud", 1, 0)})
        child = e.world.history[-1]["births"][0]
        self.assertEqual(e.energy[pid], 11)
        self.assertEqual(e.energy[child], 8)
        self.assertEqual(e.world.people[child]["cell"], (1, 0))
        self.assertEqual(e.world.people[child]["parents"], (pid,))
        self.assertEqual(e.world.people[child]["units"], 0)
        e2 = Ecology(1, {(0, 0): "g", (1, 0): "g"}, {}, 3)
        p2 = e2.spawn((0, 0), 15)
        e2.step({p2: ("bud", 1, 0)})
        self.assertEqual(e2.energy[p2], 14)
        self.assertEqual(e2.world.history[-1]["births"], [])

    def test_replay_and_fork(self):
        e = Ecology(3, {(0, 0): "g"}, {}, 3)
        pid = e.spawn((0, 0), 10, units=1)
        e.step({pid: ("eat",)})
        text = e.dump()
        loaded = Ecology.load(text)
        self.assertEqual(loaded.dump(), text)
        self.assertEqual(loaded.energy, e.energy)
        self.assertEqual(loaded.world.history, e.world.history)
        fork = e.fork()
        fork.step({pid: ("wait",)})
        self.assertEqual(e.world.tick, 1)
        self.assertEqual(fork.world.tick, 2)
        self.assertEqual(e.energy[pid], 17)
        self.assertEqual(fork.energy[pid], 16)


if __name__ == "__main__":
    unittest.main()
