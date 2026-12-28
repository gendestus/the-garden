import random
import unittest
from unittest.mock import patch

from colony import Colony
from ecology import Ecology
from hopper.acceptance_colony import Contract as Contract


class Independent(unittest.TestCase):
    def test_menu_and_relative_weights(self):
        e = Ecology(2,{(0,0):'plain',(1,0):'spring',(0,1):'plain'},{(1,0):1},2)
        a = e.spawn((0,0),16,1)
        e.spawn((1,0),16,1)
        c = Colony(e,3)
        for key in c.genes[a]:
            c.genes[a][key] = [0.0]*8
        c.genes[a]['give'] = [0,1,2,0,1,1,2,1]
        with patch.object(c._rng,'choices',return_value=[('wait',)]) as draw:
            c.choose(a)
        self.assertEqual(draw.call_args.args[0],[('wait',),('take',),('drop',),('eat',),
                                                 ('give','p2'),('move',0,1),('bud',0,1)])
        import math
        for j,weight in enumerate(draw.call_args.kwargs['weights']):
            self.assertAlmostEqual(weight,1 if j==4 else math.exp(-6))

    def test_exact_mutation_and_replay(self):
        e = Ecology(2,{(0,0):'plain',(1,0):'spring'}, {},2)
        a = e.spawn((0,0),32)
        c = Colony(e,19)
        c.genes[a]['bud'][0] = 1000
        rng = random.Random(19)
        for _ in range(56):
            rng.uniform(-1,1)
        rng.random()
        c.step()
        child, = e.world.history[-1]['births']
        for verb in ('wait','take','drop','eat','move','give','bud'):
            self.assertEqual(c.genes[child][verb],
                             [v+rng.gauss(0,.1) for v in c.genes[a][verb]])
        twin = c.fork()
        for _ in range(40):
            c.step()
            twin.step()
        self.assertEqual(c.dump(),twin.dump())
