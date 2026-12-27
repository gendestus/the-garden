from unittest import TestCase

import numpy as np

from island_policy import initialize
from rosetta import contexts, dictionary, probes, simulate, translate
from commons import Commons, N
from silence import rollout


class RosettaTests(TestCase):
    def setUp(self):
        self.x = initialize(22)['x']
        self.y = initialize(23)['x']

    def test_distribution_and_identity_dictionary(self):
        grid,p = contexts(self.x)
        self.assertEqual(len(grid),144)
        np.testing.assert_allclose(p[:,:6].sum(1),1)
        np.testing.assert_allclose(p[:,6:].sum(1),1)
        mapping,cost = dictionary(self.x,self.x)
        np.testing.assert_array_equal(mapping,np.arange(9))
        np.testing.assert_array_equal(cost.diagonal(),0)

    def test_replay(self):
        args = 22,200,self.x,3
        base,tape,frames = simulate(*args,record=True,ticks=70)
        self.assertEqual(len(frames['frames']),70)
        for word in range(1,9):
            result = simulate(*args,tape=tape,replace=(word,word),ticks=70)[0]
            np.testing.assert_array_equal(base,result)
        changed = simulate(*args,tape=tape,replace=(1,2),ticks=70)[0]
        self.assertTrue(changed[:,5].sum()>0)
        self.assertTrue((changed[:,5]<=changed[:,3]).all())

    def test_identity_preserves_mixed_world(self):
        expected = rollout(22,self.x,4,200,guest=self.y,ticks=80)[0]
        actual = simulate(22,200,self.x,4,self.y,np.arange(9),ticks=80)[0]
        np.testing.assert_array_equal(actual[:,:2],expected[:,:2])
        self.assertEqual(actual[:,5].sum(),0)
        self.assertGreater(actual[:,4].sum(),0)

    def test_only_crossing_messages_change(self):
        w = Commons(1,22,200,0)
        w.pos[0] = [[0,i] for i in range(N)]
        m = np.zeros_like(w.energy)
        m[0,[7,8]] = [1,3]
        raw,mapped,cross = translate(w,m,np.zeros((1,N,N)),np.array([0,2,3,1,4,5,6,7,8]))
        np.testing.assert_array_equal(mapped[0,6:10],[1,2,2,3])
        np.testing.assert_array_equal(raw[~cross],mapped[~cross])

    def test_same_focal_for_every_branch(self):
        rows = list(probes(22,self.x,3,201))
        self.assertEqual(len(rows),27)
        for j in range(3):
            subset = [r for r in rows if r[1]==j]
            self.assertEqual(len({tuple(r[:5]) for r in subset}),1)
            self.assertEqual([r[5] for r in subset],list(range(9)))
