import unittest

import numpy as np

from four_ticks import Trace
from island_policy import initialize
from quiet_study import contributions, factorial, outcomes
from reply_study import branches


class QuietTests(unittest.TestCase):
    def test_endpoints_match_reply(self):
        w = Trace(3405,1,243,{3405:initialize(3405)['x']})
        w.start = 1
        self.assertIsNotNone(w.find())
        old = branches(w,'erased')
        new = factorial(w)
        self.assertEqual(new['reply'],old['reply'])
        for mask,name in ((0,'seven'),(7,'quiet')):
            self.assertEqual(new['paths'][mask],old['paths'][name]['meals'])
        w.w.energy[0,w.receiver] = 0
        absent = factorial(w)
        self.assertFalse(absent['reply'])
        self.assertTrue(all(p==absent['paths'][0] for p in absent['paths']))

    def test_contributions(self):
        v = np.arange(8,dtype=float)
        np.testing.assert_allclose(list(contributions(v).values()),[1,2,4])
        v = np.zeros(8)
        v[7] = 1
        np.testing.assert_allclose(list(contributions(v).values()),[1/3]*3)
        v = np.random.default_rng(123).normal(size=(8,23))
        np.testing.assert_allclose(sum(contributions(v).values()),v[7]-v[0],atol=1e-12)

    def test_windows(self):
        self.assertEqual(outcomes([[2,0],[4,1],[8,2],[32,3]]),[3,1,2,4])
