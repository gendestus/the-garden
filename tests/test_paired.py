import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np

from garden_agency import paired as p
from garden_agency.batch import N, MENU, draws, initial
from garden_agency.nonlinear import Nonlinear, witness


class Paired(unittest.TestCase):
    def test_logits(self):
        self.assertEqual(witness(), [4,3,4])
        rng = np.random.default_rng(35)
        state = initial([95100])
        state["genes"] = rng.normal(size=(1,N,1,127))
        features = [rng.random((1,N,1 if j < 3 else 16)) for j in range(7)]
        actual = Nonlinear(state).score(features)
        for i in [0,15,63]:
            w = state["genes"][0,i,0]
            for k,verb in enumerate(MENU):
                x = [1.] + [f[0,i,0 if j<3 else k] for j,f in enumerate(features)]
                h = np.maximum(0, np.array(x) @ w[:64].reshape(8,8))
                expected = w[64:].reshape(7,9)[verb] @ np.r_[1.,h]
                self.assertAlmostEqual(expected, actual[0,i,k])

    def test_matching_draws(self):
        for tick in (0,1,511):
            a,b = [draws([95991,95992],tick,shape) for shape in p.SHAPES.values()]
            for j in (0,1):
                np.testing.assert_array_equal(a[j],b[j])
            self.assertEqual(b[2].shape,(2,N,1,127))

    def test_gate(self):
        def arm(count,value):
            return [dict(seed=p.HOLDOUT+i,occupancy=value,final=int(i<count),
                         births=0,deaths=0,families=0) for i in range(64)]
        rows = dict(genes=arm(64,5), relu=arm(58,6),script=arm(64,6))
        self.assertFalse(p.compare(rows)["pilot_pass"])
        rows["relu"] = arm(58,7)
        result = p.compare(rows)
        self.assertTrue(result["pilot_pass"])
        self.assertEqual(result["relu_minus_linear"]["paired_gap"],2)
        rows["genes"].reverse()
        with self.assertRaises(ValueError):
            p.compare(rows)

    def test_resume(self):
        class Fixture:
            stop = True
            def map(self, fn, jobs, chunksize):
                if fn == p.generation:
                    if self.stop and jobs[0][:1] == ("relu",) and jobs[0][2]==1:
                        raise InterruptedError
                    return [fn((*job[:-1],710000)) for job in jobs]
                return [fn((seeds,weights,mode,3,log)) for seeds,weights,mode,_,log,_ in jobs]
        pool = Fixture()
        with tempfile.TemporaryDirectory() as d, patch.multiple(
                p, ROOT=Path(d), PUBLIC=Path(d), GENERATIONS=2, HORIZON=3,
                CANDIDATES=4, CHECKPOINTS=(0,1,2), DEV=95200):
            with self.assertRaises(InterruptedError):
                p.train(pool)
            pool.stop = False
            a = p.train(pool)
            records = (Path(d)/"development.json").read_text()
            (Path(d)/"paired.npz").unlink()
            b = p.train(pool)
            for k in p.SHAPES:
                np.testing.assert_array_equal(a[k],b[k])
                np.testing.assert_array_equal(a[k][:,0],np.load(Path(d)/f"{k}-2.npy"))
            self.assertEqual(records,(Path(d)/"development.json").read_text())
            self.assertEqual(list(json.loads(records)),["0","1","2"])
