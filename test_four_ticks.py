import unittest

import numpy as np

from four_ticks import ARMS, METRICS, Trace, encounter, metrics, override, replaced, window
from four_ticks_study import aggregate, estimate
from island_policy import initialize
from restless import MIXED, Orchard, TARGET


class FourTicksTests(unittest.TestCase):
    def setUp(self):
        self.weights = {s:initialize(s)['x'] for s in TARGET}

    def test_prior_selection_and_rollout_match(self):
        for seed in (3403,3405,MIXED):
            old = Orchard(seed,1,243,self.weights)
            new = Trace(seed,1,243,self.weights)
            old.start = new.start = 1
            event = old.find()
            self.assertIsNotNone(event)
            self.assertEqual(event,new.find())
            np.testing.assert_array_equal(old.memory,new.memory)
            target = new.future('target')
            expected = old.branch('target')[0]
            for row in expected[:4]:
                self.assertEqual(row[1],len(target[:row[1]]))
                self.assertEqual(window(target,new.sender,new.receiver,row[1])[3],
                                 sum(sum(z>=0 for z in f['won']) for f in target[:row[1]]))
                from restless import FIELDS
                self.assertEqual(window(target,new.sender,new.receiver,row[1])[3],
                                 row[2+FIELDS.index('population_meals')])

    def test_override(self):
        self.assertEqual(override('restore',5,2),2)
        self.assertEqual(override('block',2,2),0)
        self.assertEqual([override(a,2,2) for a in ARMS[4:]],[1,2,3,4])
        self.assertEqual(override('restore',3,5),3)
        self.assertEqual(override('block',5,5),5)

    def test_aggregation_and_common_prefix(self):
        for i in range(10):
            rec = encounter(3405,i,248,self.weights)
            if 'event' in rec:
                break
        self.assertEqual(len(rec['prefix']),9)
        s,r = rec['event'][2:4]
        self.assertEqual(rec['prefix'][-1]['source'][r],s)
        first = [p[0] for p in rec['paths'].values()]
        for f in first:
            self.assertEqual(f['pos'],first[0]['pos'])
            self.assertEqual(f['energy'],first[0]['energy'])
        self.assertEqual(rec['paths']['silent'][0]['heard'][r],0)
        ticks,totals = aggregate(rec)
        np.testing.assert_allclose(totals['random'],np.mean([totals[a] for a in ARMS[4:]],axis=0))
        self.assertEqual(len(ticks['silent']),32)

    def test_meals_and_replacement(self):
        def f(w):
            return dict(won=w)
        a = [f([1,1,-1]),f([-1,-1,-1])]
        b = [f([1,-1,1]),f([-1,2,-1])]
        self.assertEqual(window(a,0,1,2),[1,0,2,2])
        self.assertEqual(window(b,0,1,2),[0,1,2,3])
        self.assertEqual(replaced(a,b,0,1,2),1)
        self.assertEqual(replaced(b,a,0,1,2),0)

    def test_triple_join(self):
        f = dict(won=[2,2,2],pos=[[1,1],[1,2],[2,1]],end=[[1,1],[1,2],[2,1]],
                 energy=[1]*3,failed=[False]*3,sent=[0]*3,source=[-1]*3,zone=[2,2,-1])
        values = dict(zip(METRICS,metrics(f,0,1,f)))
        for name in ('shared','triple','joined','others_meals'):
            self.assertEqual(values[name],1)
        self.assertEqual(estimate([0,0]),[2,0,None,None])
