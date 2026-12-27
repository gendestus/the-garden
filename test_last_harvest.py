import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

import last_harvest_study as study
from island_policy import initialize


class LastHarvestTests(unittest.TestCase):
    def test_many_sources_wraparound_and_empty_ring(self):
        stock = np.arange(1,25).reshape(12,2)
        initial = stock.copy()
        live = np.array([1,0,1,0, 0,0,0,0, 0,0,0,1],bool)
        sent,received = study.relay(stock,live)
        np.testing.assert_array_equal(stock[0],initial[0]+initial[3])
        np.testing.assert_array_equal(stock[2],initial[2]+initial[1])
        np.testing.assert_array_equal(stock[4:8],initial[4:8])
        np.testing.assert_array_equal(stock[11],initial[8:].sum(0))
        np.testing.assert_array_equal(initial.sum(1)+received-sent,stock.sum(1))
        self.assertFalse(sent[live].any())
        self.assertFalse(received[~live].any())
        self.assertEqual(study.relay(stock,live)[0].sum(),0)

    def test_local_and_relay_match_without_shipping(self):
        with patch.multiple(study,COUNT=8,SPLIT=10112,LIFE=128,HORIZON=256):
            weights = {1:initialize(13)['x']}
            local = study.run(1,weights,'local')
            with patch.object(study,'relay',return_value=(np.zeros(8),np.zeros(8))):
                np.testing.assert_array_equal(study.run(1,weights,'relay'),local)

    def test_contrast_uses_regions_and_includes_extinctions(self):
        data = np.zeros((2,1,12,len(study.FIELDS)))
        data[1,0,:2,:2] = 1
        with TemporaryDirectory() as tmp:
            study.publish(Path(tmp),{1:data,2:np.zeros_like(data)})
            with Path(tmp,'contrast.csv').open() as f:
                row = next(csv.DictReader(f))
            self.assertAlmostEqual(float(row['difference']),1/3)
            self.assertAlmostEqual(float(row['upper']),(1+study.t.ppf(.975,2))/3)
