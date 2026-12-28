"""Keep the director's contract in normal discovery after the A001 handoff."""
import unittest
from agency import resolve
from hopper.acceptance import Contract as Contract


class Review(unittest.TestCase):
    def test_invalid_recipient_with_funded_sender(self):
        positions = dict(a=(0,0),b=(1,1),c=(0,2))
        carried = dict(a=1,b=0,c=0)
        for target in ('a','b','c','missing'):
            with self.subTest(target=target):
                result = resolve(positions,carried,{},dict(a=('give',target)),list(positions),2)
                self.assertEqual(result,(carried,{}))

    def test_existing_stock_can_fund_outgoing_action(self):
        positions = dict(a=(0,0),b=(1,0),c=(2,0))
        for order in ('abc','bac'):
            self.assertEqual(resolve(positions,dict(a=1,b=1,c=0),{},
                                     dict(a=('give','b'),b=('give','c')),list(order),2),
                             (dict(a=0,b=1,c=1),{}))
