import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np

import inheritance_study as study
from island_policy import initialize


class InheritanceTests(unittest.TestCase):
    def test_mutation_only_at_birth(self):
        traits = np.array([[[2,2],[2,2]],[[4,0],[1,1]]])
        study.mutate(traits,np.array([[False,True],[True,False]]),
                     np.array([[.1,.9],[.1,.9]]))
        self.assertEqual(traits.tolist(),[[[2,2],[3,1]],[[4,0],[1,1]]])

    def test_census(self):
        with patch.multiple(study,COUNT=6,SPLIT=9122,LIFE=256,HORIZON=256):
            weights = {1:initialize(13)['x']}
            x = np.array([study.run(1,weights,*arm) for arm in study.ARMS])
            np.testing.assert_array_equal(x[...,0]-x[...,1],study.N*x[...,2])
            np.testing.assert_array_equal(x[...,8]-x[...,9],x[...,10])
            np.testing.assert_array_equal(x[-1,...,0],x[-1,...,3]/2)
            self.assertFalse(x[-1,...,2].any())
            self.assertTrue(x[0,...,5].any())
            self.assertTrue(x[0,...,2].any())

    def test_include_empty_islands_and_pair_maps(self):
        x = np.zeros((4,1,3,len(study.FIELDS)))
        x[0,0,0,:5] = [8,2,6/16,8,1]
        with TemporaryDirectory() as tmp:
            study.publish(Path(tmp),{1:x,2:np.zeros_like(x)})
            with Path(tmp,'contrasts.csv').open() as f:
                row = next(csv.DictReader(f))
            self.assertAlmostEqual(float(row['excess']),1/16)
            self.assertLess(float(row['lower']),0)
            self.assertIn('unresolved',Path(tmp,'field-note-35.md').read_text())
