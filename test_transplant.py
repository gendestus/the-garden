import unittest
from first_populations import alive, founders
from transplant import observe, plant

ACTIONS = ("wait", "take", "drop", "eat", "move", "give", "bud")


def make_genome():
    return {
        action: [0.1 * (i + 1) + 0.01 * j for j in range(8)]
        for i, action in enumerate(ACTIONS)
    }


class TestTransplant(unittest.TestCase):
    def test_copy_isolation(self):
        genome = make_genome()
        colony = plant(81, genome)
        self.assertEqual(colony.genes["p1"], genome)
        for action in ACTIONS:
            self.assertIsNot(colony.genes["p1"][action], genome[action])
        genome["wait"][0] = 999.0
        self.assertNotEqual(colony.genes["p1"]["wait"][0], 999.0)
        colony.genes["p1"]["wait"][0] = -1.0
        self.assertEqual(genome["wait"][0], 999.0)

    def test_unchanged_neighbors(self):
        genome = make_genome()
        colony = plant(82, genome)
        fresh = founders(82)
        self.assertEqual(set(colony.genes), set(fresh.genes))
        self.assertEqual(colony.genes["p1"], genome)
        for i in range(2, 13):
            self.assertEqual(colony.genes[f"p{i}"], fresh.genes[f"p{i}"])

    def test_untreated_replay(self):
        self.assertEqual(plant(84, None).genes, founders(84).genes)
        self.assertEqual(observe(84, None, limit=16), observe(84, None, limit=16))
        self.assertEqual(
            observe(84, make_genome(), limit=16),
            observe(84, make_genome(), limit=16),
        )

    def test_zero_horizon(self):
        expected = {
            "seed": 85,
            "stop": 0,
            "alive": 12,
            "lineage_ticks": 0,
            "descendants": 0,
            "remaining": 1,
        }
        self.assertEqual(observe(85, make_genome(), limit=0), expected)
        self.assertEqual(observe(85, None, limit=0), expected)

    def test_lineage_ledger(self):
        colony = plant(86, make_genome())
        family = {"p1"}
        lineage_ticks = 0
        descendants = 0
        while colony.eco.world.tick < 32 and alive(colony):
            lineage_ticks += len(set(alive(colony).values()) & family)
            colony.step()
            for newborn in colony.eco.world.history[-1]["births"]:
                parents = colony.eco.world.people[newborn]["parents"]
                if parents and parents[0] in family and newborn not in family:
                    family.add(newborn)
                    descendants += 1
        expected = {
            "seed": 86,
            "stop": colony.eco.world.tick,
            "alive": len(alive(colony)),
            "lineage_ticks": lineage_ticks,
            "descendants": descendants,
            "remaining": len(set(alive(colony).values()) & family),
        }
        self.assertEqual(observe(86, make_genome(), limit=32), expected)

    def test_observe_keys_and_bounds(self):
        result = observe(87, make_genome(), limit=16)
        self.assertEqual(
            set(result),
            {"seed", "stop", "alive", "lineage_ticks", "descendants", "remaining"},
        )
        self.assertEqual(result["seed"], 87)
        self.assertLessEqual(result["stop"], 16)
        self.assertTrue(result["stop"] == 16 or result["alive"] == 0)
        self.assertLessEqual(result["remaining"], result["alive"])
        self.assertGreaterEqual(result["lineage_ticks"], 0)
        self.assertGreaterEqual(result["descendants"], 0)
        self.assertLessEqual(result["lineage_ticks"], 16 * (1 + result["descendants"]))


if __name__ == "__main__":
    unittest.main()
