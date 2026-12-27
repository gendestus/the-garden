import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import generations_study as g
from island_policy import initialize
from silence import choose


class GenerationsTests(unittest.TestCase):
    def test_inheritance(self):
        w = g.Commons(2,5000,5111,0)
        w.energy[:] = 0
        w.energy[0,10] = 80
        age = np.full((2,16),40)
        family = np.tile(np.arange(16),(2,1))
        depth = np.zeros_like(age)
        memory = np.ones((2,16,13))
        w.inbox[:] = 7
        born = g.births(w,memory,age,family,depth,np.random.default_rng(2))
        self.assertEqual(born.tolist(),[1,0])
        self.assertEqual(w.energy.sum(),80)
        self.assertEqual(w.energy[0,10],40)
        self.assertEqual(family[0,0],10)
        self.assertEqual(depth[0,0],1)
        self.assertEqual(age[0,0]+w.inbox[0,0]+memory[0,0].sum(),0)
        self.assertEqual(abs(w.pos[0,0]-w.pos[0,10]).sum(),1)

    def test_slot_draws_match_old_mixed_world(self):
        x,y = [initialize(i)['x'] for i in (3401,3402)]
        a,b = [g.Commons(2,5000,5111,0) for _ in range(2)]
        m = np.zeros((2,16,13))
        for left,right in zip(g.decisions(a,m,x,y,np.tile(np.arange(16)>=8,(2,1))),
                              choose(b,m,x,y)):
            np.testing.assert_allclose(left,right)

    def test_founders_expire(self):
        with patch.object(g,'COUNT',3),patch.object(g,'LIFE',4),patch.object(g,'HORIZON',12):
            x = g.run(1,1,{1:initialize(1)['x']},'free')
            self.assertTrue(np.all(x[:,:,:3]==0))

    def test_paired_control(self):
        groups = {k:np.full((2,4,3,len(g.FIELDS)),v,dtype=float)
                  for k,v in [((1,1),4),((2,2),8),((1,2),5)]}
        np.testing.assert_allclose(g.paired(groups,0),-1)
        with TemporaryDirectory() as tmp:
            g.publish(Path(tmp),groups)
            self.assertIn('G005',Path(tmp,'Generations.md').read_text())
