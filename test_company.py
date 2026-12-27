import unittest
from unittest.mock import patch

import numpy as np

import company_study
from company import ARMS, FocalDraw, advance, habitat, run
from island import N
from island_policy import initialize


class CompanyTests(unittest.TestCase):
    def test_dry_destinations(self):
        for layout in ('clustered', 'dispersed'):
            w, dry = habitat(8, 91, 12, 0, 36, layout)
            for start, food, empty in zip(w.pos, w.sites, dry):
                self.assertEqual(len(set(w.flat(np.vstack((start, food, empty))))), N+72)

    def test_interventions(self):
        for blocks in (True, False):
            for consumes in (True, False):
                w, _ = habitat(1, 31, 22, 0, 12, 'clustered')
                w.stats['taken'] = np.zeros(1, dtype=int)
                w.pos[0, 0] = [2, 2]
                w.pos[0, 1:] = [2, 3]
                w.site_idx[0, 0] = w.flat(w.pos[0, 1])
                advance(w, np.array([4]), w.pos[:, 1:].copy(), blocks, consumes)
                self.assertEqual(w.pos[0, 0, 1], 2 if blocks else 3)
                self.assertEqual(w.ready[0, 0], 32 if consumes else 0)
                self.assertEqual(w.stats['taken'][0], int(consumes))

    def test_focal_harvest_priority(self):
        w, _ = habitat(1, 31, 22, 0, 12, 'clustered')
        w.stats['taken'] = np.zeros(1, dtype=int)
        w.pos[0, :2] = w.sites[0, 0]
        advance(w, np.array([5]), w.pos[:, 1:].copy(), False, True)
        self.assertEqual(w.stats['taken'][0], 0)
        self.assertEqual(w.energy[0, 0], 100)
        self.assertEqual(w.ready[0, 0], 32)

    def test_matched_draws(self):
        full = np.random.default_rng(44)
        one = FocalDraw(np.random.default_rng(44))
        for _ in range(6):
            np.testing.assert_array_equal(full.random((3, N))[:, :1], one.random((3, 1)))

    def test_no_body_response_when_weights_zero(self):
        x = initialize(44)['x'] * 0
        key = (44, 12, 'dispersed', .25)
        for arm in ('000','100','dry','random'):
            w, scores = run(key, x, arm, 5, update=0, ticks=40)
            if arm == '000':
                reference = w.pos[:, 0].copy()
            np.testing.assert_array_equal(reference, w.pos[:, 0])
            self.assertTrue(np.isfinite(scores).all())

    def test_paired_contrasts(self):
        rows = [[1,12,'clustered',0,'frozen',a,0,i,0,0,0,0,0,0]
                for i, a in enumerate(ARMS)]
        with patch.object(company_study, 'EVAL', 1):
            effects = {r[-2]:r[-1] for r in company_study.contrasts(rows)}
        self.assertEqual([effects[m] for m in ('visibility','blocking','consumption')], [4,2,1])
        self.assertIsNone(effects['food_100'])
