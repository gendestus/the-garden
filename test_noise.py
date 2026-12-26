import csv
import unittest

import numpy as np

from noise_study import process
from unreliable import (LENGTH, backward, bayes, draws, initialize, network, rng, roster,
                        thresholds, train, vocabulary)


class NoiseTests(unittest.TestCase):
    def setUp(self):
        self.maps = np.array([[0,0,1,1,2,2,3,3], [1,1,2,2,3,3,0,0]])

    def test_balanced_disjoint(self):
        self.assertEqual(vocabulary().shape, (2520,8))
        for k in (2,4,8):
            scores = []
            for target in (.25,.45,.6):
                ids, score = roster(rng(81), k, target)
                unseen, _ = roster(rng(82), k, target, ids)
                self.assertFalse(set(ids) & set(unseen))
                for row in vocabulary()[ids]:
                    np.testing.assert_array_equal(np.bincount(row), [2]*4)
                scores.append(score)
            self.assertTrue(scores[0] < scores[1] < scores[2])

    def test_single_switch_and_bayes(self):
        batch = draws(rng(83), 2, 128, 1, 0)
        changes = np.diff(batch[0], axis=0) != 0
        np.testing.assert_array_equal(changes.sum(0), np.ones(128))
        self.assertTrue(changes[7:16].any(0).all())
        # Opposite meanings make perfect feedback decisive after the first guess.
        scores = bayes(self.maps, batch, 'single', 0)
        self.assertTrue(((~scores).sum(0) <= 2).all())
        stable = draws(rng(83), 2, 128, 0, 0)
        self.assertTrue(bayes(self.maps, stable, 'none', 0)[1:].all())

    def test_feedback_is_not_score(self):
        batch = draws(rng(84), 2, 4, 0, 0)
        batch[0].fill(0)
        batch[-1].fill(0)
        batch[2][0] = True
        outcomes = thresholds(self.maps, batch)
        self.assertTrue(outcomes[:,0].all())
        self.assertFalse(outcomes[0,1].any())
        self.assertTrue(outcomes[1:].all())
        for arm in ('memory','gru'):
            state = initialize(85, arm)
            hits, _, path = network(state, arm, self.maps, batch, trace=True)
            np.testing.assert_array_equal(hits[0], 1-path[0][1])
            np.testing.assert_array_equal(hits[1], path[1][1])
            clean = (*batch[:2], np.zeros_like(batch[2]), *batch[3:])
            np.testing.assert_array_equal(network(state, arm, self.maps, clean)[0][0], hits[0])

    def test_gru_derivatives(self):
        state = initialize(86, 'gru')
        batch = draws(rng(87), 2, 6, 2, .15)
        _, log, _ = network(state, 'gru', self.maps, batch, training=True)
        grads = backward(state, log)

        def loss():
            from speakers import predict
            from unreliable import gated
            h = np.zeros((6, state['r'].shape[0]))
            losses = []
            for marks, _, actions, rewards, _, event, *_ in log:
                p = predict(state, marks, h)[np.arange(6),actions]
                losses.append(-np.log(np.where(rewards, p, 1-p)))
                h, _ = gated(state, h, event)
            return np.mean(losses)

        for key in 'berv':
            indices = np.arange(grads[key].size).reshape(grads[key].shape)
            for block in np.split(indices, 3 if key in 'er' else 1, axis=-1):
                part = block.ravel()
                index = part[np.abs(grads[key].flat[part]).argmax()]
                old = state[key].flat[index]
                state[key].flat[index] = old + 1e-5
                plus = loss()
                state[key].flat[index] = old - 1e-5
                minus = loss()
                state[key].flat[index] = old
                self.assertAlmostEqual((plus-minus)/2e-5, grads[key].flat[index], places=7)

    def test_outputs(self):
        states = {arm: train(88, self.maps, arm, 2) for arm in ('memory','gru')}
        import io
        buffers = [io.StringIO() for _ in range(3)]
        process([csv.writer(b) for b in buffers], 88, 2, 'low', 'familiar', self.maps, states, 32)
        counts = [len(b.getvalue().splitlines()) for b in buffers]
        self.assertEqual(counts, [108,24,2*LENGTH])
