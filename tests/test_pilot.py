import json
from unittest.mock import patch
import garden_agency.pilot as pilot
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
        pop = np.zeros((32,64,7,8))
        pop[5] = 10
        chosen = offspring(pop, np.eye(32)[5], 99, 999)
        self.assertTrue((chosen > 9).all())
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "train.npz"
            save_state(path, 1, chosen, np.zeros((1,32)))
            with np.load(path, allow_pickle=False) as a:
                np.testing.assert_array_equal(chosen, a["pop"])
                self.assertEqual(int(a["generation"]), 1)
        a, scores = train_one((99, 999, chosen, 3))
        self.assertEqual(a.shape, chosen.shape)
        self.assertEqual(scores.shape, (32,))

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

    def test_training_schedule(self):
        self.assertEqual(pilot.CHECKPOINTS, (0,16,32,64,128,256,384,512))
        self.assertEqual(pilot.REPS * pilot.CANDIDATES * pilot.MAPS * pilot.GENERATIONS, 524288)
        self.assertFalse(set(pilot.DEVELOPMENT).intersection(range(100000, 200064)))
        def fake(job):
            seeds, weights, *_ = job
            self.assertEqual(seeds, list(range(116380,116384))*4)
            return [dict(occupancy=i % 4) for i in range(len(weights))]
        with patch.object(pilot, "simulate", side_effect=fake) as mock:
            _, scores = train_one((7, 511, np.zeros((32,64,7,8)), 1))
            self.assertEqual(mock.call_count, 8)
            np.testing.assert_array_equal(scores, np.full(32, 1.5))

    def test_resume_at_diagnostic(self):
        class Pool:
            stop = False

            def map(self, fn, jobs):
                if self.stop and jobs[0][1] == 1:
                    raise InterruptedError
                return [(pop+1, np.arange(32)+g) for _,g,pop,_ in jobs]

        def fake(pool, seeds, mode, policies):
            self.assertEqual(seeds, pilot.DEVELOPMENT)
            return [dict(occupancy=float(p[0,0,0]), final=1, families=1) for p in policies]

        pool = Pool()
        with tempfile.TemporaryDirectory() as d, patch.multiple(
                pilot, ROOT=Path(d), PUBLIC=Path(d), GENERATIONS=2,
                CHECKPOINTS=(0,1,2), evaluate=fake):
            pool.stop = True
            with self.assertRaises(InterruptedError):
                pilot.train(pool)
            pool.stop = False
            resumed = pilot.train(pool)
            records = (Path(d)/"development.json").read_text()
            self.assertEqual([r["generation"] for r in json.loads(records)], [0,1,2])
            (Path(d)/"training.npz").unlink()
            np.testing.assert_array_equal(resumed, pilot.train(pool))
            np.testing.assert_array_equal(resumed, np.load(Path(d)/"rosters-2.npy"))
            self.assertEqual(records, (Path(d)/"development.json").read_text())
