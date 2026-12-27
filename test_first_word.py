from unittest import TestCase

import numpy as np

from first_word import FULL, N, WINDOW, contact, dictionaries, outcomes, spatial, translate
from island_policy import initialize
from rosetta import simulate


class FirstWordTests(TestCase):
    def test_single_does_not_swap_unrelated_marks(self):
        maps = dictionaries(3)['single']
        raw = np.array([[6,8,3,0,6,8,1,0]*2])
        source = np.array([[8]*4+[0]*8+[8]*4])
        for reverse in (False, True):
            got = translate(raw,source,maps,reverse)
            expected = raw.copy()
            expected[0,1 if not reverse else 9] = 6
            expected[0,8 if not reverse else 0] = 8
            np.testing.assert_array_equal(got,expected)

    def test_dictionary_pairs(self):
        maps = dictionaries(16)
        for key,m in maps.items():
            if key!='single':
                np.testing.assert_array_equal(m[1,m[0]],np.arange(9))
        for i in range(16):
            a,b = maps[f'with{i}'][0],maps[f'without{i}'][0]
            self.assertEqual(a[6],8)
            self.assertNotEqual(b[6],8)
            self.assertEqual((a!=b).sum(),2)
        for j in (1,2,3,4,5,7,8):
            self.assertEqual((maps[f'broken{j}'][0]!=FULL).sum(),2)

    def test_matches_previous_full_translation_in_both_orders(self):
        xy = [initialize(k)['x'] for k in (15,16)]
        for rev in (0,1):
            maps = dictionaries(1)['full']
            got = contact(xy,rev,maps,4,240,75)
            ref = simulate(3502,240,xy[rev],4,xy[1-rev],maps[rev],ticks=75)[0]
            np.testing.assert_array_equal(got,ref[:,[0,1,5]])

    def test_spatial_window_and_sender_survival(self):
        pos = np.zeros((WINDOW+2,1,N,2),int)
        pos[1,0,0,0] = 2
        energy = np.ones(pos.shape[:3],int)
        energy[10:,0,1] = 0
        wins = np.full((WINDOW+1,1,N),-1)
        wins[3,0,:2] = 4
        vals = outcomes(pos,energy,wins,*[np.array([a]) for a in (1,0,0,1,4)],
                        np.array([[0,0]]),np.array([[0,0]]))
        np.testing.assert_array_equal(vals[0],[1,0,1,0,1,1,1,1,8,32,8,32])

    def test_paired_first_event_and_beacon(self):
        for kind in ('first','beacon'):
            states = []
            for arm in ('target','silent','common'):
                rows,_ = spatial(3405,initialize(23)['x'],4,243,80,kind,arm)
                self.assertTrue(rows)
                self.assertEqual(len(rows),len(set(r[0] for r in rows)))
                if kind=='beacon':
                    self.assertTrue(all(r[3] is None and r[15] is None for r in rows))
                states.append([r[:5] for r in rows])
            self.assertEqual(states[0],states[1])
            self.assertEqual(states[0],states[2])
