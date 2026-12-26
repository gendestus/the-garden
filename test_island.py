import unittest

import numpy as np

from island import Islands, N, SIDE
from island_policy import episode, initialize


class IslandTests(unittest.TestCase):
    def setUp(self):
        self.w = Islands(1, 37, 0, 1)
        self.w.energy.fill(0)
        self.w.energy[0,:3] = 64
        self.w.pos[0,:3] = [[0,0], [0,2], [0,3]]
        self.w.ready.fill(900)

    def step(self, actions=(), marks=(), channel='vocal'):
        a = np.zeros((1,N), int)
        m = a.copy()
        a[0,:len(actions)] = actions
        m[0,:len(marks)] = marks
        self.w.step(a, m, channel)

    def test_borders_and_bodies(self):
        c = self.w.observe()
        self.assertEqual(c.shape, (1,N,25))
        self.assertEqual(c[0,0,11], 0)
        self.assertEqual(c[0,0,12], 1)
        self.assertEqual(c[0,0,14], 5)
        self.step([1,3,3])
        # Third agent cannot follow the second into a just-vacated square.
        np.testing.assert_array_equal(self.w.pos[0,:3], [[0,0],[0,1],[0,3]])

    def test_contested_square(self):
        self.step([4,3])
        self.assertEqual(self.w.stats['contests'][0],1)
        self.assertEqual((self.w.pos[0,:2,1]==1).sum(),1)

    def test_energy_order_death_and_regrowth(self):
        w = self.w
        w.pos[0,0] = w.sites[0,0]
        w.ready[0,0] = 0
        w.energy.fill(0)
        w.energy[0,:2] = 1
        self.step([5])
        self.assertEqual(w.energy[0,0],40)
        self.assertEqual(w.lifetime[0,1],0)
        for _ in range(31):
            self.step([5,5])
        self.assertEqual(w.stats['meals'][0],1)
        self.step([5])
        self.assertEqual(w.stats['meals'][0],2)
        self.assertFalse(w.energy[0,1:].any())
        w.energy[0,0] = 100
        w.ready[0,0] = 0
        self.step([5])
        self.assertEqual(w.energy[0,0],100)

    def test_hearing_range_and_cost(self):
        self.w.pos[0,2] = [0,5]
        self.step(marks=[7,0,4])
        np.testing.assert_array_equal(self.w.inbox[0,:3], [0,7,0])
        np.testing.assert_array_equal(self.w.energy[0,:3], [62,63,62])
        self.w.pos[0,2] = [0,4]
        self.step(marks=[5], channel='free')
        np.testing.assert_array_equal(self.w.inbox[0,:3], [0,5,5])
        self.assertEqual(self.w.energy[0,0],61)
        self.step(marks=[5], channel='cut')
        self.assertFalse(self.w.inbox.any())
        self.assertEqual(self.w.energy[0,0],59)
        self.step(marks=[5], channel='silent')
        self.assertEqual(self.w.energy[0,0],58)

    def test_scramble_preserves_silence_and_inventory(self):
        for _ in range(12):
            self.step(marks=[1,0,8],channel='scrambled')
            self.assertEqual(sorted(self.w.inbox[0,[0,2]].tolist()), [1,8])
        self.assertGreater(self.w.stats['altered'][0],0)
        self.assertEqual(self.w.stats['emitted'][0],24)

    def test_repeatable_and_bounded(self):
        x = initialize(41)['x']
        a, scores = episode(2,41,2,0,'vocal',x,True)
        b, _ = episode(2,41,2,0,'vocal',x)
        np.testing.assert_array_equal(a.lifetime,b.lifetime)
        self.assertTrue(np.isfinite(scores).all())
        self.assertTrue(((a.pos>=0)&(a.pos<SIDE)).all())
        self.assertEqual(a.symbols.sum(), a.stats['emitted'].sum())
        self.assertEqual(a.stats['decisions'].sum(), a.lifetime.sum()+(a.energy==0).sum())

    def test_free_shuffle_does_not_bill(self):
        for _ in range(12):
            self.step(marks=[1,0,8],channel='free_shuffle')
        self.assertGreater(self.w.stats['altered'][0],0)
        self.assertEqual(self.w.stats['cost'][0],0)
        np.testing.assert_array_equal(self.w.energy[0,:3], [52,52,52])

    def test_frozen_comparison_prices(self):
        from island_study import evaluate
        x = initialize(41)['x']
        for arm in ('vocal','free'):
            rows = evaluate(41, arm, x, 2)
            self.assertEqual({r['test'] for r in rows}, {'normal','shuffle','mute'})
            for row in rows:
                self.assertGreater(row['emitted'],0)
                self.assertEqual(row['cost'], 0 if arm=='free' else row['emitted'])
                if row['test']=='mute':
                    self.assertEqual(row['delivered'],0)
