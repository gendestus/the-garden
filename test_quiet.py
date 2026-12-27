import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

import numpy as np

from four_ticks import Trace
from island_policy import initialize
from quiet_study import contributions, factorial, outcomes, publish
from reply_study import branches


class QuietTests(unittest.TestCase):
    def test_endpoints_match_reply(self):
        w = Trace(3405,1,243,{3405:initialize(3405)['x']})
        w.start = 1
        self.assertIsNotNone(w.find())
        old = branches(w,'erased')
        new = factorial(w)
        self.assertEqual(new['reply'],old['reply'])
        for mask,name in ((0,'seven'),(7,'quiet')):
            self.assertEqual(new['paths'][mask],old['paths'][name]['meals'])
        w.w.energy[0,w.receiver] = 0
        absent = factorial(w)
        self.assertFalse(absent['reply'])
        self.assertTrue(all(p==absent['paths'][0] for p in absent['paths']))

    def test_contributions(self):
        v = np.arange(8,dtype=float)
        np.testing.assert_allclose(list(contributions(v).values()),[1,2,4])
        v = np.zeros(8)
        v[7] = 1
        np.testing.assert_allclose(list(contributions(v).values()),[1/3]*3)
        v = np.random.default_rng(123).normal(size=(8,23))
        np.testing.assert_allclose(sum(contributions(v).values()),v[7]-v[0],atol=1e-12)

    def test_windows(self):
        self.assertEqual(outcomes([[2,0],[4,1],[8,2],[32,3]]),[3,1,2,4])

    def test_publication_includes_protocol_and_paired_estimates(self):
        rows = [dict(index=i, event=[1]*12, reply=True, raw=7, actions=[1,5],
                     marks=[3,6], paths=[[[4,0]] if mask & 1 and i else []
                                           for mask in range(8)])
                for i in range(2)]
        with TemporaryDirectory() as tmp, patch('quiet_study.COUNT',2):
            out = Path(tmp)
            publish(out,{3405:rows})
            protocol = (out/'Quiet.md').read_bytes()
            self.assertIn(b'G003-L',protocol)
            self.assertEqual(protocol,Path('Quiet.md').read_bytes())
            self.assertIn('[Protocol](Quiet.md)',(out/'field-note-26.md').read_text())
            with (out/'estimates.csv').open(newline='') as f:
                values = {(r['metric'],r['contrast']):float(r['delta'])
                          for r in csv.DictReader(f)}
            self.assertEqual(len(values),40)
            self.assertEqual(values['by8','quiet_minus_seven'],.5)
            self.assertAlmostEqual(values['by8','action'],.5)
            self.assertEqual(values['by8','broadcast'],0)
            self.assertEqual(values['by8','memory'],0)
