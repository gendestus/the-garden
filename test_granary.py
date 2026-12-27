import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np
import granary_study as g
import generations_study as prior
from island_policy import initialize


class GranaryTests(unittest.TestCase):
    def test_stock_and_ration(self):
        w = g.Orchard(1,7000,7111,0)
        w.energy.fill(0)
        w.pos[0,:3] = w.sites[0,0]+np.array([[0,0],[0,1],[1,0]])
        w.energy[0,:3] = [100,12,20]
        w.gain = np.zeros_like(w.energy)
        w.gain[0,0] = 48
        old = w.energy+1
        old[0,0] = 80
        stock = np.zeros_like(w.ready)
        legacy = stock.copy()
        priority = np.arange(g.N)[None,:]
        g.distribute(w,stock,legacy,old,priority)
        self.assertEqual(stock.sum(),27)
        self.assertEqual(w.energy[0,1],12)
        legacy[0,0] = 10
        w.gain.fill(0)
        _,paid,prior_used = g.distribute(w,stock,legacy,w.energy.copy(),priority)
        self.assertEqual((stock.sum(),paid.sum(),prior_used.sum()),(3,24,10))
        self.assertEqual(w.energy[0,:3].tolist(),[100,36,20])

    def test_baseline_and_release(self):
        weights = {i:initialize(i)['x'] for i in (1,2)}
        params = dict(COUNT=3,LIFE=32,HORIZON=128,SPLIT=7112)
        with patch.multiple(g,**params),patch.multiple(prior,**params),TemporaryDirectory() as tmp:
            data = np.array([g.run(1,2,weights,k) for k in g.ARMS])
            with patch.object(prior,'Commons',side_effect=lambda n,s,p,i:g.Orchard(n,7000,p,i)), \
                 patch.object(prior,'stream',side_effect=lambda s,p,i,k:g.stream(7000,p,i,k)):
                base = prior.run(1,2,weights,'free')
            np.testing.assert_array_equal(data[0][:,:,[0,1,3,4]],base[:,:,[0,1,2,6]])
            g.publish(Path(tmp),{(1,1):data,(1,2):data})
            self.assertIn('G007',Path(tmp,'Granary.md').read_text())
            self.assertTrue(Path(tmp,'field-note-33.md').is_file())
