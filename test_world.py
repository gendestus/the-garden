import unittest
from world import World


def make():
    return World(7, {(0, 0): "grass", (1, 0): "grass"}, {(0, 0): 1}, 2)


class TestWorld(unittest.TestCase):
    def test_replay_after_restore(self):
        w = make()
        a = w.spawn((0, 0))
        b = w.spawn((1, 0), units=1)
        w.step({a: ("take",), b: ("give", a)})
        text = w.dump()
        w2 = World.load(text)
        self.assertEqual(w2.dump(), text)
        self.assertIsInstance(next(iter(w2.terrain)), tuple)
        self.assertIsInstance(w2.people[a]["cell"], tuple)
        self.assertIsInstance(w2.history[0]["events"][a]["intent"], tuple)
        w.step({a: ("drop",)})
        w2.step({a: ("drop",)})
        self.assertEqual(w.dump(), w2.dump())
        self.assertNotIn(w2.spawn((2, 0)), {a, b})

    def test_branch_isolation(self):
        w = make()
        a = w.spawn((0, 0), units=1)
        branch = w.fork()
        branch.step({a: ("drop",)})
        self.assertEqual(w.tick, 0)
        self.assertEqual(w.history, [])
        self.assertEqual(w.people[a]["units"], 1)
        self.assertEqual(branch.tick, 1)
        self.assertEqual(branch.people[a]["units"], 0)
        self.assertEqual(branch.ground[(0, 0)], 2)

    def test_lineage_and_death(self):
        w = make()
        parent = w.spawn((0, 0), units=1)
        child = w.spawn((1, 0), parents=(parent,))
        self.assertEqual(w.people[child]["parents"], (parent,))
        self.assertEqual(w.people[child]["born"], 0)
        w.step({}, deaths=(parent,))
        self.assertEqual(w.people[parent]["died"], 1)
        self.assertEqual(w.people[parent]["units"], 0)
        self.assertEqual(w.ground[(0, 0)], 2)
        w.step({})
        self.assertNotIn(parent, w.history[-1]["priority"])
        self.assertIn(child, w.history[-1]["priority"])

    def test_conservation(self):
        w = make()
        a = w.spawn((0, 0), units=1)
        b = w.spawn((1, 0), units=1)
        total = sum(w.ground.values()) + sum(p["units"] for p in w.people.values())
        w.step({a: ("give", b), b: ("drop",)}, deaths=(b,))
        self.assertEqual(total, sum(w.ground.values()) + sum(p["units"] for p in w.people.values()))

    def test_failed_attempts(self):
        w = World(3, {}, {}, 2)
        a = w.spawn((0, 0))
        b = w.spawn((2, 0), units=1)
        w.step({a: ("take",), b: ("give", a)})
        ev = w.history[0]["events"]
        self.assertTrue(ev[a]["attempted"])
        self.assertFalse(ev[a]["success"])
        self.assertFalse(ev[b]["success"])
        self.assertEqual(ev[a]["before"], ev[a]["after"])

    def test_recipient_zero_net_success(self):
        w = World(3, {}, {}, 2)
        a = w.spawn((0, 0), units=1)
        b = w.spawn((1, 0), units=1)
        w.step({a: ("give", b), b: ("drop",)})
        ev = w.history[0]["events"]
        self.assertTrue(ev[b]["success"])
        self.assertEqual(ev[b]["before"], ev[b]["after"])
        self.assertTrue(ev[a]["success"])


if __name__ == "__main__":
    unittest.main()
