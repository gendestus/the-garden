import copy
import random
import unittest

from first_populations import founders
from transmission import redraw, run

VERBS = ("wait", "take", "drop", "eat", "move", "give", "bud")


class TestRedraw(unittest.TestCase):
    def test_exact_redraw_order(self):
        c = founders(71)
        ids = list(c.genes)[:2]
        rng = random.Random(71)
        redraw(c, ids, rng)
        expected_rng = random.Random(71)
        for birth_id in ids:
            expected = {
                verb: [expected_rng.uniform(-1, 1) for _ in range(8)]
                for verb in VERBS
            }
            self.assertEqual(c.genes[birth_id], expected)
            self.assertEqual(list(c.genes[birth_id]), list(VERBS))
        self.assertEqual(rng.uniform(-1, 1), expected_rng.uniform(-1, 1))

    def test_redraw_leaves_other_residents_unchanged(self):
        c = founders(72)
        before = copy.deepcopy(c.genes)
        target = list(c.genes)[0]
        redraw(c, [target], random.Random(72))
        for resident_id in before:
            if resident_id != target:
                self.assertEqual(c.genes[resident_id], before[resident_id])
        self.assertNotEqual(c.genes[target], before[target])
        before_empty = copy.deepcopy(c.genes)
        redraw(c, [], random.Random(73))
        self.assertEqual(c.genes, before_empty)

    def test_redraw_no_shared_lists(self):
        c = founders(73)
        ids = list(c.genes)[:2]
        redraw(c, ids, random.Random(73))
        for verb in VERBS:
            self.assertIsNot(c.genes[ids[0]][verb], c.genes[ids[1]][verb])
        self.assertEqual(len({id(values) for values in c.genes[ids[0]].values()}), 7)
        original = c.genes[ids[1]]["wait"][0]
        c.genes[ids[0]]["wait"][0] = 999.0
        self.assertEqual(c.genes[ids[1]]["wait"][0], original)


class TestRun(unittest.TestCase):
    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            run(71, "clone", limit=8)
        with self.assertRaises(ValueError):
            run(71, "", limit=8)
        with self.assertRaises(ValueError):
            run(71, "INHERIT", limit=8)

    def test_reproducibility(self):
        for mode in ("inherit", "redraw"):
            self.assertEqual(run(74, mode, limit=16), run(74, mode, limit=16))

    def test_result_shape_and_bounds(self):
        result = run(75, "inherit", limit=16)
        self.assertEqual(
            set(result),
            {"seed", "mode", "stop", "alive", "decisions", "births", "first_birth"},
        )
        self.assertEqual(result["seed"], 75)
        self.assertEqual(result["mode"], "inherit")
        self.assertLessEqual(result["stop"], 16)
        self.assertGreaterEqual(result["alive"], 0)
        self.assertGreaterEqual(result["decisions"], 0)
        self.assertGreaterEqual(result["births"], 0)
        if result["first_birth"] is not None:
            self.assertGreaterEqual(result["first_birth"], 1)
            self.assertLessEqual(result["first_birth"], result["stop"])
        self.assertEqual(
            run(75, "redraw", limit=0),
            {
                "seed": 75,
                "mode": "redraw",
                "stop": 0,
                "alive": 12,
                "decisions": 0,
                "births": 0,
                "first_birth": None,
            },
        )

    def test_agreement_through_first_birth(self):
        found = None
        for seed in range(71, 80):
            result = run(seed, "inherit", limit=32)
            if result["first_birth"] is not None:
                found = (seed, result["first_birth"])
                break
        self.assertIsNotNone(found, "no first birth in seeds 71-79 within 32")
        seed, first_birth = found
        inherit = run(seed, "inherit", limit=first_birth)
        redrawn = run(seed, "redraw", limit=first_birth)
        self.assertEqual(inherit["mode"], "inherit")
        self.assertEqual(redrawn["mode"], "redraw")
        for key in ("seed", "stop", "alive", "decisions", "births", "first_birth"):
            self.assertEqual(inherit[key], redrawn[key], key)
        self.assertEqual(inherit["first_birth"], first_birth)
        self.assertEqual(inherit["stop"], first_birth)
        if first_birth > 1:
            before_inherit = run(seed, "inherit", limit=first_birth - 1)
            before_redraw = run(seed, "redraw", limit=first_birth - 1)
            for key in ("seed", "stop", "alive", "decisions", "births", "first_birth"):
                self.assertEqual(before_inherit[key], before_redraw[key], key)
            self.assertIsNone(before_inherit["first_birth"])


if __name__ == "__main__":
    unittest.main()
