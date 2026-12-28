"""Director-owned A001 contract checks, separate from Hopper's tests."""
import copy
import unittest
from agency import resolve


class Contract(unittest.TestCase):
    def check(self, start, actions, end, order='abc', ground=None, left=None):
        args = [dict(a=(0,0), b=(1,0), c=(2,0)), dict(zip('abc',start)),
                ground or {}, actions, list(order), 1]
        before = copy.deepcopy(args)
        result = resolve(*args)
        self.assertEqual(args,before)
        self.assertEqual(result,(dict(zip('abc',end)),left or {}))
        self.assertIsNot(result[0],args[1])
        self.assertIsNot(result[1],args[2])

    def test_competing(self):
        gifts = dict(a=('give','b'),c=('give','b'))
        self.check([1,0,1],gifts,[0,1,1])
        self.check([1,0,1],gifts,[1,1,0],'cba')

    def test_no_forwarding(self):
        moves = dict(a=('give','b'),b=('give','c'))
        self.check([1,0,0],moves,[0,1,0])
        self.check([1,1,0],moves,[1,0,1],'bac')

    def test_ground(self):
        moves = dict(a=('give','b'),b=('take',))
        pile = {(1,0):1}
        self.check([1,0,0],moves,[0,1,0],'abc',pile,pile)
        self.check([1,0,0],moves,[1,1,0],'bac',pile)
        self.check([1,0,0],dict(a=('drop',)),[0,0,0],left={(0,0):1})

    def test_invalid(self):
        for target in ('c','missing','a'):
            self.check([1,0,0],dict(a=('give',target)),[1,0,0])
