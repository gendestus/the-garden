import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np

import contributors_study as c
from island_policy import initialize


class ContributorTests(unittest.TestCase):
    def test_complement(self):
        rank = np.arange(16)[None,:]
        a,b = [c.assign(rank,'half',flip) for flip in (0,1)]
        self.assertEqual(a.sum(),8)
        np.testing.assert_array_equal(a,~b)
        family = np.array([[0,0,15]])
        self.assertEqual(np.take_along_axis(a,family,1).tolist(),[[True,True,False]])

    def test_paid_storage_and_open_access(self):
        w = c.Orchard(1,8000,8111,0)
        w.pos[0,:3] = w.sites[0,0]+np.array([[0,0],[1,0],[0,1]])
        w.energy.fill(0)
        w.energy[0,:3] = [100,100,10]
        old = w.energy.copy()
        old[0,:2] = 80
        w.gain = np.zeros_like(old)
        w.gain[0,:2] = 48
        stock = np.zeros_like(w.ready)
        traits = np.zeros_like(old,bool)
        traits[0,0] = True
        p = np.arange(16)[None,:]
        c.account(w,stock,old,p,traits,2)
        self.assertEqual(w.energy[0,:3].tolist(),[98,100,10])
        self.assertEqual(stock.sum(),27)
        w.gain.fill(0)
        _,_,paid,own = c.account(w,stock,w.energy.copy(),p,traits,2)
        self.assertEqual((paid.sum(),own.sum(),stock.sum()),(24,0,3))
        self.assertEqual(w.energy[0,2],34)

    def test_census(self):
        with patch.multiple(c,COUNT=3,SPLIT=8112,LIFE=32,HORIZON=128),TemporaryDirectory() as tmp:
            weights = {1:initialize(1)['x']}
            x = np.array([c.run(1,weights,*arm) for arm in c.ARMS])
            np.testing.assert_array_equal(x[...,0]+x[...,1],x[...,2])
            np.testing.assert_array_equal(x[...,9],x[...,7]-x[...,8])
            np.testing.assert_array_equal(x[...,10]+x[...,11],x[...,8])
            self.assertEqual(x[-1,...,7].sum(),0)
            c.publish(Path(tmp),{1:x})
            self.assertIn('G008',Path(tmp,'Contributors.md').read_text())
            self.assertTrue(Path(tmp,'field-note-34.md').is_file())
