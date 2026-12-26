import unittest

import numpy as np

from transfer import compare, EVAL


class TransferTests(unittest.TestCase):
    def test_direction_and_scale(self):
        sender = np.eye(4, 8)
        receiver = np.vstack([np.eye(4), np.eye(4)])
        shifted = np.roll(receiver, 1, axis=1)
        fixed = np.zeros((4, 8))
        fixed[:, 0] = 1
        exact, hits = compare([6, 7, 8], [(sender, receiver), (sender, shifted), (fixed, receiver)])
        np.testing.assert_array_equal(exact, [[1, 0, 1], [1, 0, 1], [.25, .25, .25]])
        np.testing.assert_array_equal(hits[:2], exact[:2]*EVAL)
        self.assertEqual(hits[2,0], hits[2,2])

    def test_reproducible_fresh_draws(self):
        pair = (np.full((4,8), .125), np.full((8,4), .25))
        result = compare([6,7], [pair,pair])
        np.testing.assert_array_equal(result[0], np.full((2,2), .25))
        np.testing.assert_array_equal(result[1], compare([6,7], [pair,pair])[1])
        np.testing.assert_array_equal(result[1][:,0], result[1][:,1])
