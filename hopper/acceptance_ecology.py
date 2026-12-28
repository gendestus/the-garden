"""Independent checks for the A003 proposal."""
import json
import unittest
from ecology import Ecology


def make():
    return Ecology(17,{(x,0):'plain' for x in range(4)},{},2)


class Contract(unittest.TestCase):
    def test_gift_timing(self):
        e = make()
        a,b = e.spawn((0,0),5,1),e.spawn((1,0),1)
        e.step({a:('give',b),b:('eat',)})
        h = e.world.history[-1]
        self.assertEqual(h['deaths'],[b])
        self.assertEqual(e.world.ground,{(1,0):1})
        self.assertEqual(e.world.people[b]['died'],1)
        self.assertEqual(e.energy[b],0)
        self.assertFalse(h['events'][b]['success'])
        self.assertEqual(h['events'][b]['after'],0)

    def test_eat(self):
        e = make()
        a = e.spawn((0,0),1,1)
        e.step({a:('eat',)})
        event = e.world.history[-1]['events'][a]
        self.assertEqual((event['energy_before'],event['energy_after']),(1,8))
        self.assertEqual(e.energy[a],8)
        self.assertTrue(event['success'])
        self.assertEqual(e.world.people[a]['units'],0)

    def test_claims(self):
        e = make()
        a,b = e.spawn((0,0),16),e.spawn((2,0),16)
        e.step({a:('move',1,0),b:('bud',-1,0)})
        h = e.world.history[-1]
        first,last = h['priority']
        self.assertTrue(h['events'][first]['success'])
        self.assertFalse(h['events'][last]['success'])
        self.assertEqual(len(h['births']),int(first==b))
        self.assertEqual(sum(e.energy.values()),30)
        self.assertEqual(sum(p['cell']==(1,0) for p in e.world.people.values()),1)

    def test_branch(self):
        e = make()
        a = e.spawn((0,0),16)
        e.step({a:('bud',1,0)})
        child, = e.world.history[-1]['births']
        self.assertEqual(e.energy,{a:7,child:8})
        self.assertEqual(e.world.people[child]['parents'],(a,))
        self.assertNotIn(child,e.world.history[-1]['events'])
        text = e.dump()
        json.loads(text)
        x,y = e.fork(),Ecology.load(text)
        for _ in range(9):
            for branch in (x,y):
                branch.step({a:('move',1,0),child:('move',1,0)})
            self.assertEqual(x.dump(),y.dump())
        self.assertEqual(e.dump(),text)
        self.assertEqual(sum(y.energy.values()),0)

    def test_vacancy_and_bounds(self):
        e = make()
        a,b = e.spawn((0,0),15),e.spawn((1,0),15)
        e.step({a:('move',1,0),b:('move',1,0)})
        self.assertEqual(e.world.people[a]['cell'],(0,0))
        self.assertEqual(e.world.people[b]['cell'],(2,0))
        e.step({a:('move',0,1),b:('bud',1,0)})
        self.assertEqual(e.energy,{a:13,b:13})
        self.assertEqual(e.world.people[a]['cell'],(0,0))
