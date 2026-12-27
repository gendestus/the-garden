import unittest

from four_ticks import Trace
from island_policy import initialize
from return_signal_study import GROUPS, compare, decompose, probability, probe


class ReturnSignalTests(unittest.TestCase):
    def test_parts(self):
        for x in (0,1):
            for y in (0,1):
                d = decompose(dict(send=.25,open=x),dict(send=.75,open=y),.45,.65)
                self.assertAlmostEqual(d['voice_part']+d['route_part'],.75*y-.25*x)
                self.assertAlmostEqual(d['inbox_part'],.15)
                self.assertAlmostEqual(d['other_part'],.35)

    def test_matched_replay(self):
        for seed in GROUPS:
            world = Trace(seed,1,243,{s:initialize(s)['x'] for s in GROUPS})
            world.start = 1
            self.assertIsNotNone(world.find())
            d = compare(world)
            self.assertEqual(d,compare(world))
            for arm,name in [('target','intact'),('silent','erased')]:
                frames = world.future(arm)
                s,r = world.sender,world.receiver
                p = d[name]
                self.assertEqual(p['actual_send'],int(frames[1]['sent'][s]==world.target))
                self.assertEqual(p['actual_delivery'],int(frames[1]['source'][r]==s and
                                                          frames[2]['heard'][r]==world.target))
                self.assertEqual(p['inbox'],frames[1]['heard'][s])
                self.assertAlmostEqual(p['delivery'],p['open']*p['send'])
            world.w.energy[0,world.sender] = 0
            self.assertEqual(probability(world,0),0)
            self.assertEqual(probe(world),0)
