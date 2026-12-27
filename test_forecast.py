import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

import forecast_study as f
from island_policy import initialize


class ForecastTests(unittest.TestCase):
    def test_route(self):
        stock = np.zeros((8,3),int)
        stock[:,0] = [48,0,0,100,0,47,0,0]
        score = np.zeros_like(stock,float)
        score[0,1] = score[3,1] = score[6,1] = 1
        score[1,2] = .9
        score[2,1] = .8
        live = np.ones(8,bool)
        live[3] = False
        before = stock.copy()
        sent,received = f.dispatch(stock,live,score,np.zeros((2,8,3)))
        before[0,0] -= 24
        before[1,2] += 24
        np.testing.assert_array_equal(stock,before)
        self.assertEqual((sent.sum(),received.sum()),(24,24))

    def test_features(self):
        w = f.Orchard(4,11000,11121,0)
        w.energy.fill(0)
        w.energy[0,:2] = [41,40]
        w.pos[0,:2] = w.sites[0,0]+np.array([[0,0],[2,0]])
        code = f.features(w)
        self.assertEqual(code[0,0]%36,2)
        self.assertEqual(code[1,0]%36,35)
        np.testing.assert_allclose(f.rates(np.array([[0,0],[8,6]])),[.5,.7])

    def test_train_then_freeze(self):
        with patch.multiple(f,COUNT=8,TRAIN=11122,SPLIT=11123,LIFE=128,HORIZON=256):
            weights = {1:initialize(13)['x']}
            table = f.run(1,weights,'fit')
            self.assertGreater(table[:,1].sum(),0)
            self.assertTrue((table[:,0]>=table[:,1]).all())
            before = table.copy()
            local = f.run(1,weights,'local',table)
            self.assertEqual(local[...,7:9].sum(),0)
            a = f.run(1,weights,'forecast',table)
            np.testing.assert_array_equal(table,before)
            self.assertTrue((a[...,-1]<=16).all())

    def test_region_inference(self):
        x = np.zeros((3,1,12,len(f.FIELDS)))
        x[0,0,:2,-1] = 1
        table = np.zeros((f.BINS,2))
        with TemporaryDirectory() as tmp:
            f.publish(Path(tmp),{1:(x,table),2:(0*x,table)})
            with Path(tmp,'contrast.csv').open() as file:
                r = next(csv.DictReader(file))
            self.assertAlmostEqual(float(r['difference']),1/3)
            self.assertAlmostEqual(float(r['upper']),(1+f.t.ppf(.975,2))/3)
