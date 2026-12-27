import unittest

from four_ticks import Trace
from island_policy import initialize
from second_knock_study import GROUPS, erase, estimate, lead_site, outcomes, replay


class SecondKnockTests(unittest.TestCase):
    def test_route_filter(self):
        for rule,expected in [('none',[False,False]),('sender',[True,False]),
                              ('others',[False,True]),('all',[True,True])]:
            self.assertEqual([erase(rule,s,4) for s in (4,5)],expected)

    def test_site_zero_and_window(self):
        paths = dict(natural=dict(meals=[[2,0]]),silent=dict(meals=[[1,0],[4,2]]))
        self.assertEqual(lead_site(paths),0)
        self.assertEqual(outcomes(paths['silent'],0)['catchup'],0)
        paths['silent']['meals'].append([32,0])
        self.assertEqual(outcomes(paths['silent'],0)['catchup'],1)
        paths['silent']['meals'].append([2,1])
        self.assertIsNone(lead_site(paths))

    def test_pairing(self):
        self.assertEqual(estimate([(1,0),(2,1)])[3:],[1,1,1])
        self.assertEqual(estimate([(0,1)])[-2:],['',''])

    def test_unfiltered_replay(self):
        for seed in GROUPS:
            world = Trace(seed,1,243,{s:initialize(s)['x'] for s in GROUPS})
            world.start = 1
            self.assertIsNotNone(world.find())
            s,r = world.sender,world.receiver
            for arm,old in [('natural','target'),('silent','silent')]:
                frames = world.future(old)
                result = replay(world,arm)
                self.assertEqual(result['meals'],[[i,f['won'][s]] for i,f in enumerate(frames,1)
                    if f['won'][s]>=0 and f['won'][s]==f['won'][r]])
                self.assertEqual(result['contacts'],[[i,f['source'][r],False]
                    for i,f in enumerate(frames[:-1],2) if frames[i-1]['heard'][r]==world.target])
