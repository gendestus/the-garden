import unittest
from unittest.mock import patch

import transmission
from hopper.acceptance_transmission import Contract as Contract
from transmission_study import estimate


class Pairing(unittest.TestCase):
    def test_identical_prefix(self):
        for seed in range(71,80):
            histories = []
            def capture(s):
                c = original(s)
                records = [c.dump()]
                histories.append(records)
                advance = c.step
                def track():
                    advance()
                    if len(c.genes)==12 or not any(h['births'] for h in c.eco.world.history[:-1]):
                        records.append(c.dump())
                c.step = track
                return c
            original = transmission.founders
            with patch.object(transmission,'founders',capture):
                for mode in ('inherit','redraw'):
                    transmission.run(seed,mode,32)
            self.assertEqual(histories[0],histories[1])

    def test_paired_interval(self):
        rows = [({'stop':a},{'stop':b}) for a,b in [(256,255),(4,3),(17,16)]]
        summary = estimate(rows)
        self.assertEqual((summary['lower'],summary['upper']),(1,1))
