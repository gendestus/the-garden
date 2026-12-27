import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from unittest.mock import patch

import numpy as np
import crossing_study as c
from island_policy import initialize


class CrossingTests(unittest.TestCase):
    def test_conservation(self):
        w = c.Commons(2,6000,6111,0)
        w.energy[1,:5] = 0
        w.energy[0] = np.arange(16)+10
        w.inbox[:] = 3
        family = np.arange(32).reshape(2,16)
        age,depth = family.copy()+1,family.copy()+2
        memory = family[:,:,None].copy()+3
        before = w.energy.sum()
        c.transfer(w,memory,age,family,depth,0,1,np.random.default_rng(3))
        self.assertEqual(w.energy.sum(),before)
        self.assertEqual((w.energy>0).sum(1).tolist(),[14,13])
        for slot in (0,1):
            i = family[1,slot]
            self.assertLess(i,16)
            self.assertEqual(w.energy[0,i],0)
            self.assertEqual(w.energy[1,slot],i+10)
            self.assertEqual(age[1,slot],i+1)
            self.assertEqual(depth[1,slot],i+2)
            self.assertEqual(memory[1,slot,0],i+3)
            self.assertEqual(w.inbox[1,slot],0)
        self.assertEqual(len(set(map(tuple,w.pos[1,w.energy[1]>0]))),13)

    def test_closed_and_publication(self):
        weights = {s:initialize(s)['x'] for s in (1,2)}
        with patch.multiple(c,COUNT=3,SPLIT=6112,LIFE=16,HORIZON=64),TemporaryDirectory() as tmp:
            x = np.array([c.run(1,2,weights,k) for k in c.ARMS])
            np.testing.assert_array_equal(x[0],x[1])
            self.assertTrue((x[:,:,:,7]==0).all())
            np.testing.assert_array_equal(x[:,:,:,5],x[:,:,:,10]+x[:,:,:,11])
            c.publish(Path(tmp),{(1,1):x,(1,2):x})
            self.assertIn('G006',Path(tmp,'Crossing.md').read_text())
            self.assertTrue(Path(tmp,'field-note-32.md').is_file())
