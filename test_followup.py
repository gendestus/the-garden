import csv
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import numpy as np

import immigrant
from coincidence import permutation_test
from signaling import initialize, policy


class FollowupTests(unittest.TestCase):
    def test_permutations(self):
        perfect = np.eye(4, 8), np.tile(np.eye(4), (2, 1))
        obs, sims = permutation_test([perfect]*3, 103)
        np.testing.assert_array_equal(obs, [1, 1, 1, 0])
        self.assertEqual(sims.shape, (103, 4))
        self.assertLess(sims[:, 2].mean(), .4)
        np.testing.assert_array_equal(sims, permutation_test([perfect]*3, 103)[1])

    def test_window(self):
        self.assertIsNone(immigrant.sustained(np.r_[np.ones(15), .89]))
        self.assertEqual(immigrant.sustained(np.r_[.1, np.full(16, .9)]), 1)

    def test_adaptation(self):
        state = initialize(71)
        host = np.eye(4, 8)
        home = np.roll(host, 1, axis=0)
        copy = host.copy()
        before = state['senderw'].copy()
        scores = immigrant.adapt(state, host, home, 5)
        np.testing.assert_array_equal(host, copy)
        np.testing.assert_array_equal(state['senderw'], before)
        self.assertGreater(scores[-1, 0], .95)
        self.assertLess(scores[-1, 1], .05)
        np.testing.assert_array_equal(scores[:11], immigrant.adapt(initialize(71), host, home, 5, 10))

    def test_release_on_development_seeds(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            seeds, pairs = [31, 32], []
            for seed in seeds:
                folder = root/'populations'/str(seed)/'connected'
                folder.mkdir(parents=True)
                state = initialize(seed)
                state.update(step=1024, baseline=.98)
                state['mreceiverw'].fill(2)
                state['receiverc'][1] += 1
                path = folder/'step-1024.npz'
                np.savez(path, **state)
                pair = tuple(policy(state, role)[1] for role in ('sender','receiver'))
                pairs.append(pair)
                new = immigrant.newcomer(seed, path, pair)
                self.assertEqual(new['baseline'], .25)
                self.assertEqual(new['step'], 0)
                self.assertFalse(new['mreceiverw'].any())
                np.testing.assert_array_equal(new['receiverc'], state['receiverc'])
                with self.assertRaises(ValueError):
                    immigrant.newcomer(seed+1, path, pair)
            with patch.object(immigrant, 'UPDATES', 20):
                immigrant.generate(root, seeds, pairs, root)
            ET.parse(root/'learning.svg')
            with (root/'curves.csv').open() as f:
                self.assertEqual(len(list(csv.DictReader(f))), 8*21)
            with (root/'receivers.csv').open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 8)
            self.assertEqual(rows[0]['visitor'], '32')
            self.assertEqual(rows[2]['visitor'], '31')
