import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np

import garden
import signaling as s


class StudyTests(unittest.TestCase):
    def test_integrity(self):
        self.assertEqual(garden.integrity()['resume'], 'passed')

    def test_gradients(self):
        state = {k: np.asarray(v, dtype=float) for k, v in s.initialize(8).items()}
        obs = np.array([1, 3, 0, 3])
        action = np.array([2, 5, 1, 0])
        advantage = np.array([.75, -.25, -.25, .75])

        def loss():
            p = s.policy(state, 'sender')[1][obs]
            return np.mean(-advantage * np.log(p[np.arange(4), action])
                           + .01 * (p * np.log(p)).sum(axis=1))

        grad, _ = s.gradients(state['senderv'], s.policy(state, 'sender'), obs, action, advantage)
        for suffix, expected in grad.items():
            param = state['sender'+suffix]
            for index in np.ndindex(param.shape):
                original = param[index]
                param[index] = original + 1e-5
                plus = loss()
                param[index] = original - 1e-5
                minus = loss()
                param[index] = original
                self.assertAlmostEqual((plus-minus)/2e-5, expected[index], places=7)

    def test_replay(self):
        state = s.initialize(42)
        intact, shuffled, cut = [s.trial(state, x, True)[2] for x in ('intact','shuffled','cut')]
        for field in ('target', 'receiver_uniform', 'emitted'):
            for other in (shuffled, cut):
                np.testing.assert_array_equal(intact[field], other[field])
        source = shuffled['source_trial']
        np.testing.assert_array_equal(np.sort(source), np.arange(s.EVAL))
        np.testing.assert_array_equal(intact['emitted'][source], shuffled['delivered'])
        self.assertTrue((cut['source_trial'] == -1).all())
        self.assertFalse(np.array_equal(intact['emitted'], cut['delivered']))

    def test_resume_and_export(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            garden.train(folder, 9, 'intact', 66)
            resumed = garden.train(folder, 9, 'intact', 70)
            full = s.initialize(9)
            for _ in range(70):
                s.update(full, 'intact')
            for k in full:
                np.testing.assert_array_equal(full[k], resumed[k])
            with (folder/'metrics.csv').open() as f:
                self.assertEqual(len(list(csv.reader(f))), 71)
            hits = garden.evaluate(folder, resumed, 'connected')
            for condition in ('intact', 'shuffled'):
                with (folder/(condition+'.csv')).open() as f:
                    rows = list(csv.DictReader(f))
                    self.assertEqual(len(rows), s.EVAL)
                    self.assertEqual(sum(float(r['reward']) for r in rows), hits[condition])
