"""Check the closed A003 food and energy ledgers and checkpoint replay."""
import random
import unittest

from ecology import Ecology
from hopper.acceptance_ecology import Contract as Contract


def stock(e):
    return sum(e.world.ground.values()) + sum(p['units'] for p in e.world.people.values())


def exercise(test, seed, ticks):
    rng = random.Random(seed+5000)
    cells = [(i,j) for i in range(5) for j in range(5)]
    e = Ecology(seed,dict.fromkeys(cells,'plain'),dict.fromkeys(cells,2),3)
    for cell in cells[::2]:
        e.spawn(cell,rng.randint(16,40),rng.randrange(4))
    twin = e.fork()
    counts = [0,0,0,0]
    for t in range(ticks):
        at = {p['cell']:i for i,p in e.world.people.items() if p['died'] is None}
        food,energy = stock(e),sum(e.energy.values())
        actions = {}
        for (x,y),i in sorted(at.items()):
            dx,dy = rng.choice([(1,0),(0,1),(-1,0),(0,-1)])
            actions[i] = rng.choice([('take',),('eat',),('drop',),('wait',),
                                     ('give',at.get((x+dx,y+dy),'absent')),
                                     ('move',dx,dy),('bud',dx,dy)])
        e.step(actions)
        twin.step(actions)
        h = e.world.history[-1]
        meals = sum(a==('eat',) and h['events'][i]['success'] for i,a in actions.items())
        test.assertEqual(stock(e),food-meals)
        test.assertEqual(sum(e.energy.values()),energy+8*meals-len(at))
        test.assertEqual(set(h['events']),set(at.values()))
        living = [p['cell'] for p in e.world.people.values() if p['died'] is None]
        test.assertEqual(len(living),len(set(living)))
        test.assertEqual(len(living),len(at)+len(h['births'])-len(h['deaths']))
        test.assertEqual(e.energy,twin.energy)
        test.assertEqual(e.world.people,twin.world.people)
        test.assertEqual(e.world.ground,twin.world.ground)
        test.assertEqual(h,twin.world.history[-1])
        counts[0] += len(at)
        counts[1] += meals
        counts[2] += len(h['births'])
        counts[3] += len(h['deaths'])
        if t%13==0:
            test.assertEqual(twin.dump(),e.dump())
            twin = Ecology.load(e.dump())
    test.assertEqual(twin.dump(),e.dump())
    return counts


class Ledger(unittest.TestCase):
    def test_ledgers_and_replay(self):
        for seed in range(5):
            exercise(self,seed,45)

    def test_death_after_moving(self):
        e = Ecology(12,{(0,0):'plain',(1,0):'plain'},{(1,0):1},2)
        i = e.spawn((0,0),1,2)
        e.step({i:('move',1,0)})
        self.assertEqual(e.world.ground,{(1,0):3})
        self.assertEqual(e.world.history[-1]['deaths'],[i])
        self.assertTrue(e.world.history[-1]['events'][i]['success'])
