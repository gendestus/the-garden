import unittest
from unittest.mock import patch

import numpy as np

from commons import Commons, N, episode
from commons_study import TESTS, differences, plan, summarize
from island_policy import initialize


class CommonsTests(unittest.TestCase):
    def setUp(self):
        self.w = Commons(1, 97, 99, 0)
        self.w.pos[0,:4] = [[8,8],[8,7],[7,8],[8,9]]
        self.w.pos[0,4:] = [[0,i] for i in range(N-4)]
        self.priority = np.arange(N)[None,:]

    def collect(self, kind, n):
        self.w.kind[0,0] = kind
        self.w.need[0,0] = kind+1
        actions = np.zeros((1,N),int)
        actions[0,:n] = 5
        return self.w.harvest(actions,self.w.energy>0,self.priority)[0]

    def test_quorum_and_regrowth(self):
        self.assertEqual(self.collect(1,1).sum(),0)
        self.assertEqual(self.w.ready[0,0],0)
        np.testing.assert_array_equal(self.collect(1,3)[:3],[48,48,0])
        self.assertEqual(self.w.stats['joint63'][0],1)
        self.w.tick = 31
        self.assertEqual(self.collect(1,2).sum(),0)
        self.w.tick = 32
        self.assertEqual(self.collect(1,2).sum(),96)

    def test_large_requires_three_living(self):
        self.w.energy[0,1] = 0
        self.assertEqual(self.collect(2,3).sum(),0)
        self.assertEqual(self.collect(2,4).sum(),216)
        self.assertEqual(self.w.stats['large'][0],1)

    def test_berry_and_prefix(self):
        self.assertEqual(self.collect(0,3).sum(),24)
        self.w.tick = 63
        self.assertEqual(self.collect(2,3).sum(),216)
        self.assertEqual(self.w.stats['joint63'][0],0)

    def test_training_worlds_matched(self):
        other = Commons(1,97,99,0,False)
        joint = Commons(1,97,99,0)
        for field in ('pos','kind','sites'):
            np.testing.assert_array_equal(getattr(other,field),getattr(joint,field))
        self.assertTrue((other.need==1).all())
        self.assertTrue((self.w.observe()[0,:4,12] & 2).all())

    def test_cut(self):
        w, _ = episode(99,initialize(99)['x'],3,mode='free_cut',ticks=8)
        self.assertGreater(w.stats['emitted'].sum(),0)
        self.assertEqual(w.stats['delivered'].sum(),0)

    def test_power_limits(self):
        self.assertEqual(plan([-1,1]*4)['count'],24)
        self.assertIsNone(plan([0]*8)['count'])
        self.assertIsNone(plan([-100,100]*4)['count'])
        self.assertGreaterEqual(plan([-2,2]*4)['power'],.8)

    def test_gate_and_pilot(self):
        rows = [[s,label, (s%2)*.1 + (0 if i==0 else 10)]
                for s in range(24) for i,(label,*_) in enumerate(TESTS)]
        self.assertEqual(summarize(rows,False)[1][-1],'gate closed')
        self.assertEqual(summarize(rows,True)[0][-1],'exploratory')
        for r in rows:
            r[2] += 2
        self.assertEqual(summarize(rows,False)[1][-1],'supported')

    def test_islands_averaged_within_seed(self):
        records = [[99,a,j,j if a=='joint' else 0,0] for j in range(2)
                   for a in ('joint','independent','cut','blind','shuffle','initial')]
        with patch('commons_study.EVAL',2):
            self.assertEqual(differences(records,[99])[0][-1],.5)
            with self.assertRaises(ValueError):
                differences(records+records,[99])
