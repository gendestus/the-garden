from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

import apprenticeship_study as study
from apprenticeship import Watch, evaluate
from commons import Commons, N, episode
from island_policy import initialize


class ApprenticeshipTests(unittest.TestCase):
    def test_observer_preserves_rollouts(self):
        weights = initialize(91)['x']
        for mode in ('free','free_cut','free_shuffle','blind'):
            w = evaluate(91, weights, 3, mode, ticks=75)
            expected, _ = episode(91, weights, 3, mode=mode, ticks=75)
            for field in ('pos','lifetime','energy','inbox','ready'):
                np.testing.assert_array_equal(getattr(w,field),getattr(expected,field))
            for field in expected.stats:
                np.testing.assert_array_equal(w.stats[field],expected.stats[field])

    def setUp(self):
        self.w = Commons(1, 93, 81, 0)
        self.w.pos[0] = [[0,i] for i in range(N)]
        self.w.pos[0,:2] = [[8,8],[8,10]]
        self.w.need[0,0] = 2
        self.w.kind[0,0] = 1
        self.watch = Watch(self.w)

    def step(self, first, second):
        actions = np.zeros((1,N), int)
        actions[0,:2] = first, second
        self.watch.step(self.w, actions, np.ones_like(actions), 'free')

    def test_wait_approach_and_resolution(self):
        self.step(5,0)
        self.step(0,3)
        self.step(5,5)
        self.step(0,0)
        for k,n in dict(starts=1, waiting=2, approaches=1, retries=1,
                        resolved=1, wait_marks=2, opportunities=2).items():
            self.assertEqual(self.watch.counts[k][0], n, k)

    def test_leave_zone_ends_wait(self):
        self.step(5,0)
        self.step(1,0)
        self.step(1,0)
        self.step(0,0)
        self.assertEqual(self.watch.counts['waiting'][0],2)
        self.assertEqual(self.watch.counts['resolved'][0],0)

    def test_rates_and_missing_denominator(self):
        with patch.object(study,'EVAL',2):
            data = [[9,32,'joint',j,*[j if k=='waiting' else 0 for k in study.FIELDS]]
                    for j in range(2)]
            m = study.seed_metrics(data)[9,32,'joint']
            self.assertIsNone(m['approach'])
            self.assertEqual(m['retry'],0)
            with self.assertRaises(ValueError):
                study.seed_metrics(data+data)

    def test_resume_keeps_optimizer_and_snapshots(self):
        with TemporaryDirectory() as folder, patch.multiple(study,BATCH=2,EVAL=2):
            cache = Path(folder)
            fresh = cache/'fresh'
            fresh.mkdir()
            with patch.object(study,'STEPS',(1,)):
                study.run((97,'independent',cache))
            with patch.object(study,'STEPS',(1,2)):
                resumed = study.run((97,'independent',cache))
                full = study.run((97,'independent',fresh))
            self.assertEqual(resumed,full)
            self.assertNotEqual(full[1]['1'],full[1]['2'])
