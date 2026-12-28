"""Independent A004 checks for heritable, locally controlled behavior."""
import json
import random
import unittest

from colony import Colony
from ecology import Ecology

VERBS = ('wait','take','drop','eat','move','give','bud')


def setup_pair():
    e = Ecology(1,{(0,0):'plain',(1,0):'spring'}, {},2)
    a = e.spawn((0,0),40,1)
    b = e.spawn((1,0),40)
    return Colony(e,37),a,b


def prefer(c,i,verb):
    c.genes[i] = {v:[1000.0 if v==verb else 0.0]+[0.0]*7 for v in VERBS}


class Contract(unittest.TestCase):
    def test_genes_and_choices(self):
        c,a,b = setup_pair()
        rng = random.Random(37)
        for i in sorted([a,b]):
            self.assertEqual(c.genes[i],{v:[rng.uniform(-1,1) for _ in range(8)] for v in VERBS})
        prefer(c,a,'give')
        prefer(c,b,'wait')
        c.step()
        self.assertEqual(c.eco.world.history[-1]['events'][a]['intent'],('give',b))
        self.assertEqual(c.eco.world.people[b]['units'],1)

    def test_local_scores(self):
        c,a,b = setup_pair()
        prefer(c,a,'wait')
        c.genes[a]['wait'][0] = 100
        c.genes[a]['give'][6] = 1000
        self.assertEqual(c.choose(a),('wait',))
        c.eco.world.people[b]['units'] = 1
        self.assertEqual(c.choose(a),('give',b))

    def test_birth(self):
        e = Ecology(2,{(0,0):'plain',(1,0):'plain'}, {},2)
        a = e.spawn((0,0),16)
        c = Colony(e,7)
        prefer(c,a,'bud')
        old = json.dumps(c.genes[a],sort_keys=True)
        c.step()
        b, = c.eco.world.history[-1]['births']
        self.assertEqual(json.dumps(c.genes[a],sort_keys=True),old)
        self.assertNotEqual(c.genes[a],c.genes[b])
        self.assertIsNot(c.genes[a]['bud'],c.genes[b]['bud'])
        self.assertTrue(all(abs(x-y)<1 for v in VERBS for x,y in zip(c.genes[a][v],c.genes[b][v])))

    def test_springs_and_forks(self):
        c,a,b = setup_pair()
        for i in (a,b):
            prefer(c,i,'wait')
        for _ in range(8):
            c.step()
        self.assertEqual(c.eco.world.ground,{(1,0):1})
        self.assertEqual([h['grown'] for h in c.eco.world.history],[0]*7+[1])
        snapshot = c.dump()
        json.loads(snapshot)
        x,y = Colony.load(snapshot),c.fork()
        self.assertEqual(x.eco.world.history,c.eco.world.history)
        for _ in range(8):
            x.step()
            y.step()
        self.assertEqual(x.dump(),y.dump())
        self.assertEqual(x.eco.world.history[-1]['grown'],0)
        self.assertEqual(c.dump(),snapshot)

    def test_unforced_replay(self):
        c,_,_ = setup_pair()
        for _ in range(3):
            c.step()
        clone = Colony.load(c.dump())
        for _ in range(17):
            c.step()
            clone.step()
            self.assertEqual(c.dump(),clone.dump())
