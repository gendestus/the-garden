import unittest
from unittest.mock import patch

import numpy as np

from compass import ARMS, FIELDS, ROTATIONS, short_cycle, trial
from compass_study import contrasts
from island_policy import decide, initialize
from winter import landscape


class CompassTests(unittest.TestCase):
    def test_cycles(self):
        path = np.array([[t%2, t%4, 1, t] for t in range(9)])
        np.testing.assert_array_equal(short_cycle(path, 4), [True,False,False,False])
        np.testing.assert_array_equal(short_cycle(path, 8), [True,True,False,False])

    def test_rotation_changes_only_body_direction(self):
        w = landscape(4, 75, 97, 0, 12, 'clustered')
        cells = w.observe()[:, :1]
        cells[:, 0, 7] = 5
        cells[:, 0, 11] = 0
        cells[:, 0, 13] = 3
        w.energy = w.energy[:, :1]
        w.inbox = w.inbox[:, :1]
        args = (w, cells, np.zeros((4,1,13)), initialize(1)['x'], 'silent')
        with patch('island_policy.features', wraps=__import__('island_policy').features) as features:
            original = features(*args[:3])
            rotated = features(*args[:3])
            features.return_value = rotated
            decide(*args, body_order=ROTATIONS[:,None])
        np.testing.assert_array_equal(original[0], rotated[0])
        np.testing.assert_array_equal(original[1][...,::2], rotated[1][...,::2])
        expected = np.take_along_axis(original[1][...,1], ROTATIONS[:,None], axis=-1)
        np.testing.assert_array_equal(expected, rotated[1][...,1])

    def test_matched_encounters_and_counts(self):
        x = initialize(22)['x']
        saved = x.copy()
        data = np.stack([trial((22,12,'dispersed',0), x, a, 6, 97) for a in ARMS])
        np.testing.assert_array_equal(x, saved)
        self.assertEqual(len(list(contrasts(data))), 11)
        fields = dict(zip(FIELDS, data.transpose(2,0,1)))
        for suffix in ('','63'):
            np.testing.assert_array_equal(fields['unique'+suffix],
                1+fields['moves'+suffix]-fields['revisits'+suffix])
        self.assertTrue((fields['lifetime'] >= 63).all())
        self.assertTrue((fields['unique63'] <= 64).all())
        self.assertTrue((fields['post64'] <= 64).all())

    def test_no_directional_weight(self):
        x = initialize(15)['x']
        x[-3] = 0
        def sample(arm):
            return trial((15,6,'clustered',0), x, arm, 4, 97)
        reference = sample('random')
        for arm in ('disabled','inverted','noise'):
            np.testing.assert_array_equal(reference, sample(arm))
