import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
import season_study as study
from commons import Commons


class SeasonTests(unittest.TestCase):
    def test_shock(self):
        w = Commons(2,3401,502,3401)
        w.tick = 64
        study.season(w)
        self.assertTrue(np.all((w.ready==160)==(w.kind==0)))
        self.assertTrue(np.all(w.ready[w.kind!=0]==0))

    def test_delivery_window(self):
        steps = [i for i in range(512) if study.channel(i,'free_cut')=='free_cut']
        self.assertEqual(steps,list(range(63,159)))

    def test_interaction_and_publication(self):
        data = np.zeros((2,3,study.COUNT,len(study.FIELDS)))
        data[:,:, :,0] = np.array([[10,8,9],[9,3,5]])[:,:,None]
        np.testing.assert_allclose(study.effects(data)[:,0],[2,6,4,4])
        with TemporaryDirectory() as tmp, patch.object(study,'SEEDS',(1,2)):
            study.publish(Path(tmp),{(1,1):data,(2,2):data,(1,2):data})
            self.assertIn('G004',Path(tmp,'Season.md').read_text())
            self.assertIn('+4.00',Path(tmp,'field-note-30.md').read_text())
