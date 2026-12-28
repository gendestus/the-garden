import tempfile
import unittest
from pathlib import Path
import numpy as np

from garden_agency.batch import Batch, initial
from garden_agency.pilot import (script, uniform, offspring, summary, simulate,
                                 save_state, train_one)


class Pilot(unittest.TestCase):
    def test_forager(self):
        b = Batch(initial([91900]))
        s = b.s
        s["pos"][0, :64] = np.arange(64) + 300
        s["pos"][0, 0] = 33
        s["spring"].fill(False)
        s["spring"][0, 34] = True
        s["ground"].fill(0)
        coin = np.zeros_like(s["pack"], dtype=float)
        def decision():
            return script(b, coin)[0, 0]
        self.assertEqual(decision(), 9)
        s["energy"][0, 0] = 20
        s["ground"][0, 65] = 1
        self.assertEqual(decision(), 4)
        s["ground"][0, 33] = 1
        self.assertEqual(decision(), 1)
        s["energy"][0, 0] = 16
        self.assertEqual(decision(), 3)
        s["pack"][0, 0] = 0
        self.assertEqual(decision(), 1)
        s["ground"].fill(0)
        s["pos"][0, 1:5] = [65, 34, 1, 32]
        self.assertEqual(decision(), 0)
        self.assertEqual(uniform(b, coin+.999)[0, 0], 14)

    def test_selection_and_resume(self):
        pop = np.zeros((16,64,7,8))
        pop[5] = 10
        chosen = offspring(pop, np.eye(16)[5], 99, 999)
        self.assertTrue((chosen > 9).all())
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "train.npz"
            save_state(path, 1, chosen, np.zeros((1,16)))
            with np.load(path, allow_pickle=False) as a:
                np.testing.assert_array_equal(chosen, a["pop"])
                self.assertEqual(int(a["generation"]), 1)
        a, scores = train_one((99, 999, chosen, 3))
        self.assertEqual(a.shape, chosen.shape)
        self.assertEqual(scores.shape, (16,))

    def test_chunking(self):
        for mode in ("genes","script","uniform"):
            def run(seeds):
                return simulate((seeds, None, mode, 64, None))
            self.assertEqual(run([91910,91911]), run([91910])+run([91911]))

    def test_gate(self):
        def rows(n, value):
            return [dict(seed=200000+i, final=int(i<n), occupancy=value,
                         families=1, births=0, deaths=0) for i in range(64)]
        base = rows(64, 2.)
        self.assertTrue(summary(rows(58, 3.), base)["pilot_pass"])
        self.assertFalse(summary(rows(57, 3.), base)["pilot_pass"])
        self.assertFalse(summary(rows(64, 2.), base)["pilot_pass"])
        with self.assertRaises(ValueError):
            summary(rows(64, 3.), base[::-1])
