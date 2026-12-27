import unittest
from unittest.mock import patch

import numpy as np

from island_policy import initialize
from restless import FIELDS, HORIZONS, MIXED, N, Orchard, PERSONAL, TARGET
from restless_study import differences, summarize


class OrchardTests(unittest.TestCase):
    def setUp(self):
        self.weights = {seed:initialize(seed)['x'] for seed in TARGET}

    def select(self,seed):
        for i in range(10):
            world = Orchard(seed,i,237,self.weights)
            world.start = 1
            event = world.find()
            if event:
                return world,event
        self.fail('No sample event')

    def test_mixed_link_and_unchanged_replay(self):
        world,event = self.select(MIXED)
        self.assertNotEqual(event[4],event[5])
        self.assertEqual(event[6:8],[TARGET[event[4]],TARGET[event[5]]])
        before = world.w.tick
        rows,_ = world.branch('raw')
        self.assertEqual(world.w.tick,before)
        self.assertEqual(world.w.inbox[0,world.receiver],world.raw)
        world.reset()
        for tick in range(1,129):
            world.advance(True)
            if tick in HORIZONS:
                m = dict(zip(FIELDS,rows[HORIZONS.index(tick)][2:]))
                for key in PERSONAL:
                    self.assertEqual(m['population_'+key],world.personal[key].sum())
                    self.assertEqual(m['population_'+key],sum(m[r+'_'+key] for r in
                                                            ('sender','receiver','others')))

    def test_order_does_not_change_result(self):
        w,event = self.select(3405)
        base = w.branch('target')
        w.branch('silent')
        self.assertEqual(base,w.branch('target'))
        self.assertEqual(base[1],w.branch('raw')[1])
        branches = {a:([[a,*r[1:]] for r in base[0]],base[1]) for a in ('target','silent','common')}
        for _,_,delta in differences(3405,event,branches):
            self.assertTrue((delta==0).all())

    def test_repeated_failures_and_prefix(self):
        state = Orchard(3405,0,237,self.weights)
        w = state.w
        w.pos[0] = [[0,i] for i in range(N)]
        w.pos[0,0] = [8,8]
        w.need[0,0] = 2
        actions = np.zeros((1,N),int)
        actions[0,0] = 5
        with patch('restless.choose',return_value=(actions,np.zeros_like(actions),state.memory)):
            state.advance()
            state.reset()
            state.advance()
            self.assertEqual(state.personal['repeats'][0],1)
            self.assertEqual(state.total['new_food'],0)
            actions[0,0] = 0
            state.advance()
            actions[0,0] = 5
            state.advance()
            self.assertEqual(state.personal['repeats'][0],1)
            w.pos[0,0] = [8,11]
            w.need[0,1] = 2
            state.advance()
            self.assertEqual(state.personal['repeats'][0],1)

    def test_harvest_and_excess(self):
        state = Orchard(3403,0,237,self.weights)
        w = state.w
        w.pos[0] = [[0,i] for i in range(N)]
        w.pos[0,:3] = [[8,8],[8,7],[8,9]]
        w.need[0,0] = 2
        w.kind[0,0] = 1
        actions = np.full((1,N),5)
        with patch('restless.choose',return_value=(actions,np.zeros_like(actions),state.memory)):
            state.advance()
            self.assertEqual(state.total['excess'],1)
            self.assertEqual(state.total['joint'],1)
            self.assertEqual(state.personal['meals'].sum(),2)
            state.advance()
            self.assertEqual(state.total['harvests'],1)

    def test_skip_unmatched_and_count_islands(self):
        world,event = self.select(3403)
        base = world.branch('target')
        branches = {a:([[a,*r[1:]] for r in base[0]],base[1]) for a in ('target','silent','common')}
        rows = summarize([(3403,0,event,branches),(3403,1,event,branches),(3403,2,[],{})])
        self.assertTrue(rows)
        self.assertTrue(all(r[5:]==[2,0,None,None] for r in rows))
