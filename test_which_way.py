import unittest

import numpy as np

from four_ticks import Trace
from island_policy import initialize
from restless import MIXED, Orchard, TARGET
from which_way_study import arms, rollout, scores


class WhichWayTests(unittest.TestCase):
    def test_swap_only_heading(self):
        p = np.array([.1,.2,.3,.1,.1,.2])
        q = np.array([.2,.1,.1,.1,.2,.3])
        a = arms(p,q)
        np.testing.assert_allclose(a['allocation'],[.1,.14,.14,.14,.28,.2])
        np.testing.assert_allclose(a['uniform'][1:5],.175)
        for v in a.values():
            self.assertAlmostEqual(v.sum(),1)
        for v in ('allocation','heading'):
            np.testing.assert_allclose(arms(p,p)[v],p)

    def test_exact_weights_and_windows(self):
        row = dict(p=[.1,.2,.3,.1,.1,.2],q=[.2,.1,.1,.1,.2,.3],
                   paths=[[],[[2,3]],[[4,0]],[],[],[[32,1]]],
                   first=2,baseline=[0,[]])
        d = scores(row)
        np.testing.assert_allclose(d['target'],[.2,.5,.7])
        np.testing.assert_allclose(d['sample_target'],[0,1,1])
        np.testing.assert_allclose(d['control'],[.1,.2,.5])

    def test_matches_g003_g(self):
        policies = {s:initialize(s)['x'] for s in TARGET}
        for seed in (*TARGET,MIXED):
            old = Trace(seed,1,243,policies)
            new = Orchard(seed,1,243,policies)
            old.start = new.start = 1
            self.assertEqual(old.find(),new.find())
            s,r = old.sender,old.receiver
            control = ('raw',old.raw) if seed==MIXED else ('silent',0)
            for arm,word in [('target',old.target),control]:
                frames = old.future(arm)
                expected = [[i,f['won'][s]] for i,f in enumerate(frames,1)
                            if f['won'][s]>=0 and f['won'][s]==f['won'][r]]
                first = frames[0]['act'][r]
                self.assertEqual(rollout(new,word),(first,expected))
                self.assertEqual(rollout(new,word,first),(first,expected))
