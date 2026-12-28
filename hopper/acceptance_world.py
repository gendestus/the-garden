"""A002 director checks. These run separately from Hopper's proposed tests."""
import json
import random
import unittest

from world import World


class Contract(unittest.TestCase):
    def setUp(self):
        self.w = World(29,{(0,0):'hill'},{(0,0):2},2)
        self.a = self.w.spawn((0,0),1)
        self.b = self.w.spawn((1,0))
        self.c = self.w.spawn((2,0),1)

    def test_lineage(self):
        w,a,b = self.w,self.a,self.b
        w.step({b:('wait',)},deaths=[a])
        self.assertEqual(w.ground,{(0,0):3})
        self.assertEqual(w.people[a]['died'],1)
        self.assertEqual(w.people[a]['units'],0)
        w = World.load(w.dump())
        child = w.spawn((0,0),parents=(a,b))
        self.assertNotIn(child,(a,b,self.c))
        self.assertEqual(w.people[child]['born'],1)
        self.assertEqual(w.people[child]['parents'],(a,b))
        w.step({child:('take',)})
        self.assertNotIn(a,w.history[-1]['events'])
        self.assertEqual(w.ground,{(0,0):2})
        self.assertEqual(w.terrain,{(0,0):'hill'})

    def test_replay(self):
        w = self.w
        rng = random.Random(29)
        for tick in range(1,21):
            ids = sorted(w.people)
            rng.shuffle(ids)
            if tick==6:
                snapshot = w.dump()
                json.loads(snapshot)
                clone = World.load(snapshot)
                self.assertEqual(clone.history,w.history)
                self.assertEqual(clone.people,w.people)
            actions = {self.a:('take',) if tick%2 else ('drop',)}
            w.step(actions)
            self.assertEqual(w.history[-1]['priority'],ids)
            self.assertEqual(w.tick,tick)
            if tick>=6:
                clone.step(actions)
                self.assertEqual(clone.dump(),w.dump())

    def test_fork(self):
        w = self.w
        w.step({})
        original = w.dump()
        branch = w.fork()
        branch.step({self.a:('give',self.b)},deaths=[self.b])
        self.assertEqual(branch.ground[(1,0)],1)
        self.assertEqual(w.dump(),original)
        self.assertEqual(branch.history[-1]['deaths'],[self.b])

    def test_action_outcomes(self):
        w,a,b,c = self.w,self.a,self.b,self.c
        w.step({a:('give',b),b:('give',c)})
        e = w.history[-1]['events']
        self.assertTrue(e[a]['success'])
        self.assertEqual(e[b]['intent'],('give',c))
        self.assertTrue(e[b]['attempted'])
        self.assertFalse(e[b]['success'])
        self.assertFalse(e[c]['attempted'])
        self.assertEqual((e[b]['before'],e[b]['after']),(0,1))
        w.step({a:('take',),b:('give',c),c:('give',b)})
        e = w.history[-1]['events']
        for i in (b,c):
            self.assertTrue(e[i]['success'])
            self.assertEqual((e[i]['before'],e[i]['after']),(1,1))
