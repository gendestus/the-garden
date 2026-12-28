"""Replay tests beyond the initial A002 acceptance checks."""
import random
import unittest

from hopper.acceptance_world import Contract as Contract
from world import World


class Replay(unittest.TestCase):
    def test_repopulation(self):
        w = World(3,{}, {},2)
        a = w.spawn((-1,2),2)
        w.step({},deaths=[a])
        w.step({})
        self.assertEqual(w.history[-1]['events'],{})
        clone = World.load(w.dump())
        child = clone.spawn((-1,2),parents=(a,))
        clone.step({child:('take',)})
        self.assertEqual(w.ground,{(-1,2):2})
        self.assertEqual(clone.ground,{(-1,2):1})
        self.assertEqual(clone.people[child]['parents'],(a,))
        self.assertNotIn(child,w.people)

    def test_replay(self):
        for seed in range(12):
            exercise(self,seed,64)


def exercise(test,seed,steps):
    rng = random.Random(seed+10000)
    cells = [(x,0) for x in range(12)]
    world = World(seed,{p:'grass' for p in cells},{p:1 for p in cells},3)
    ids = [world.spawn(p,1) for p in cells]
    clone = world.fork()
    for tick in range(steps):
        actions = {i:rng.choice([('take',),('drop',),('wait',),
                                 ('give',ids[(k+1)%12]),('give',ids[k-1])])
                   for k,i in enumerate(ids)}
        deaths = [rng.choice(ids)] if tick%7==0 else []
        for w in (world,clone):
            w.step(actions,deaths)
        test.assertEqual(world.history[-1],clone.history[-1])
        test.assertEqual(world.ground,clone.ground)
        test.assertEqual(world.people,clone.people)
        test.assertEqual(sum(world.ground.values())+sum(p['units'] for p in world.people.values()),24)
        for parent in deaths:
            cell = world.people[parent]['cell']
            child = world.spawn(cell,parents=(parent,))
            test.assertEqual(child,clone.spawn(cell,parents=(parent,)))
            ids[ids.index(parent)] = child
        if tick%31==0:
            test.assertEqual(world.dump(),clone.dump())
            clone = World.load(world.dump())
    test.assertEqual(world.dump(),clone.dump())
