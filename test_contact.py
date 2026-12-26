import csv
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np

from contact_study import generate
from stranger import DRIFT, bayesian, converse, design, fit, recall, stream, vocabulary
from unreliable import initialize


class ContactTests(unittest.TestCase):
    def test_holdout_and_drift(self):
        paths, visitors, train = design(41, 128)
        self.assertEqual(np.unique(paths[:,0]).size, 128)
        self.assertFalse(np.intersect1d(train, paths).size)
        self.assertFalse(np.intersect1d(train, visitors).size)
        self.assertFalse(np.intersect1d(paths, visitors).size)
        maps = vocabulary()[paths]
        mismatch = maps != maps[:, :1]
        np.testing.assert_array_equal(mismatch.sum(axis=2), np.tile(DRIFT, (128,1)))
        self.assertTrue((mismatch[:,1:] >= mismatch[:,:-1]).all())
        for m in maps.reshape(-1,8):
            np.testing.assert_array_equal(np.bincount(m), [2]*4)

    def test_no_target_before_prediction(self):
        state = initialize(42, 'gru')
        maps = vocabulary()[:8]
        other = (maps+1) % 4
        marks = stream(42, 2).integers(8, size=(24,8))
        _, events, end = converse(state, maps, marks)
        _, alternate, _ = converse(state, other, marks)
        np.testing.assert_array_equal(events[0]//2, alternate[0]//2)
        np.testing.assert_array_equal(recall(state, events), end)
        snapshot = end.copy()
        converse(state, other, marks, end)
        np.testing.assert_array_equal(snapshot, end)

    def test_bayesian_elimination(self):
        # All four outcomes equally likely on the first encounter with a mark.
        maps = vocabulary()[[0, 630, 1260, 1890]]
        marks = np.zeros((5, len(maps)), dtype=int)
        hits = bayesian(maps, marks)
        np.testing.assert_array_equal(hits.mean(axis=1), [.25,.5,.75,1,1])

    def test_matched_initialization(self):
        _, _, ids = design(44, 8)
        models, _ = fit(44, ids, steps=0)
        for k in models['fixed']:
            np.testing.assert_array_equal(models['fixed'][k], models['meta'][k])

    def test_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            generate(root, (45,), count=8, steps=2)
            ET.parse(root/'contact.svg')
            with (root/'episodes.csv').open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 31*8)
            with (root/'accuracy.csv').open() as f:
                counts = list(csv.DictReader(f))
            self.assertEqual(len(counts), 31*24)
            for i, count in enumerate(counts):
                start = (i//24)*8
                total = sum(int(r['hits_by_turn'][i%24]) for r in rows[start:start+8])
                self.assertEqual(int(count['hits']), total)
