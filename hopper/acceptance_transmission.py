"""Independent A006 checks using development seeds only."""
import random
import unittest

from first_populations import alive, founders
from transmission import redraw, run


def fresh(rng):
    return {v:[rng.uniform(-1,1) for _ in range(8)]
            for v in ('wait','take','drop','eat','move','give','bud')}


class Contract(unittest.TestCase):
    def test_exact_redraw(self):
        c = founders(71)
        baseline = c.fork()
        ids = ['p3','p1']
        rng = random.Random(83)
        redraw(c,ids,random.Random(83))
        for i in ids:
            baseline.genes[i] = fresh(rng)
        self.assertEqual(c.dump(),baseline.dump())

    def test_empty(self):
        c = founders(72)
        text = c.dump()
        r = random.Random(72)
        state = r.getstate()
        redraw(c,[],r)
        self.assertEqual((c.dump(),r.getstate()),(text,state))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            run(73,'other',1)

    def test_initial(self):
        for mode in ('inherit','redraw'):
            self.assertEqual(run(74,mode,0),dict(seed=74,mode=mode,stop=0,alive=12,
                                                 decisions=0,births=0,first_birth=None))

    def test_paired(self):
        for seed in (75,76):
            for mode in ('inherit','redraw'):
                c = founders(seed)
                r = random.Random(seed+30000)
                n = 0
                ticks = []
                while alive(c) and c.eco.world.tick<32:
                    n += len(alive(c))
                    c.step()
                    for i in c.eco.world.history[-1]['births']:
                        ticks.append(c.eco.world.tick)
                        if mode=='redraw':
                            c.genes[i] = fresh(r)
                expected = dict(seed=seed,mode=mode,stop=c.eco.world.tick,alive=len(alive(c)),
                                decisions=n,births=len(ticks),first_birth=ticks[0] if ticks else None)
                self.assertEqual(run(seed,mode,32),expected)
