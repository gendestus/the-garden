import csv
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from unittest.mock import patch

import numpy as np

from context_study import generate, field_note
from speakers import (ARMS, WIDTH, backward, evaluate, initialize, learn, play,
                      predict, remember, schedule)


class SpeakerTests(unittest.TestCase):
    def setUp(self):
        first = np.eye(4, 8)
        self.pair = np.stack([first, np.roll(first, 1, axis=0)])

    def test_recurrent_derivative(self):
        state = initialize(41)
        draws = schedule(41, 5, 12, 0, 1)
        _, log = play(state, 'memory', self.pair, draws, training=True)
        grads = backward(state, log)

        def loss():
            hidden = np.zeros((5, WIDTH))
            losses = []
            for marks, _, choices, wins, *_ in log:
                p = predict(state, marks, hidden)[np.arange(5), choices]
                losses.append(-np.log(np.where(wins, p, 1-p)))
                _, hidden = remember(state, hidden, marks, choices, wins)
            return np.mean(losses)

        for key in 'berv':
            index = np.unravel_index(np.abs(grads[key]).argmax(), grads[key].shape)
            old = state[key][index]
            state[key][index] = old + 1e-5
            plus = loss()
            state[key][index] = old - 1e-5
            minus = loss()
            state[key][index] = old
            self.assertAlmostEqual((plus-minus)/2e-5, grads[key][index], places=7)

    def test_identity_isolation_and_reset(self):
        state = initialize(71)
        draws = schedule(71, 12, 24, 0, 2)
        identical = np.repeat(self.pair[:1], 2, axis=0)
        for arm in ('blind','memory'):
            with patch('speakers.predict', wraps=predict) as spy:
                a, _ = play(state, arm, identical, draws, False)
                b, _ = play(state, arm, identical, draws, True)
                np.testing.assert_array_equal(a,b)
                for call in spy.call_args_list:
                    self.assertIsNone(call.args[3])
                if arm == 'memory':
                    np.testing.assert_array_equal(spy.call_args_list[24].args[2], 0)

    def test_controlled_switch(self):
        for arm in ARMS:
            state, _ = learn(31, arm, self.pair, 160)
            stay, switch = evaluate(state, arm, self.pair, 31, 512)
            np.testing.assert_array_equal(stay[:4], switch[:4])
            if arm == 'blind':
                self.assertAlmostEqual(switch.mean(), .5, delta=.05)
            elif arm == 'identity':
                self.assertGreater(switch.min(), .95)
            else:
                self.assertLess(switch[4], .2)
                self.assertGreater(switch[-4:].mean(), .9)

    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d)
            pairs = [(p, None) for p in self.pair]
            result = generate([31,32], pairs, out, steps=2, count=16)
            self.assertEqual(result['conflict']['blind_ceiling'], .5)
            self.assertIn('Field Note 07', field_note(result, 2))
            ET.parse(out/'switching.svg')
            with (out/'accuracy.csv').open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 2*2*3*2*13)
            self.assertEqual({r['trials'] for r in rows}, {'16'})
