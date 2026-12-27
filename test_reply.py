import unittest

from four_ticks import Trace
from island_policy import initialize
from reply_study import FIRST, branches, score


class ReplyTests(unittest.TestCase):
    def test_natural_and_cut(self):
        w = Trace(3405,1,243,{3405:initialize(3405)['x']})
        w.start = 1
        self.assertIsNotNone(w.find())
        s,r = w.sender,w.receiver
        for first in FIRST:
            f = w.future('silent' if first=='erased' else 'target')
            result = branches(w,first)
            self.assertEqual(result['reply'],f[0]['source'][s]==r)
            paths = result['paths']
            self.assertEqual(paths['natural']['meals'],[[i,t['won'][s]] for i,t in enumerate(f,1)
                if t['won'][s]>=0 and t['won'][s]==t['won'][r]])
            self.assertEqual(paths['natural']['inbox'],f[1]['heard'][s])
            for k,word in [('three',3),('seven',7)]:
                a,b = paths[k],paths[k+'_cut']
                self.assertEqual(a['inbox'],word if result['reply'] else result['raw'])
                self.assertEqual(a['sent'],b['sent'])
                self.assertEqual(b['heard'],0)
                if not a['arrived']:
                    self.assertEqual(a,b)
                if not result['reply']:
                    self.assertEqual(a,paths['natural'])

    def test_no_reply_no_substitution(self):
        w = Trace(3405,1,243,{3405:initialize(3405)['x']})
        w.start = 1
        self.assertIsNotNone(w.find())
        w.w.energy[0,w.receiver] = 0
        result = branches(w,'intact')
        self.assertFalse(result['reply'])
        for path in result['paths'].values():
            self.assertEqual(path,result['paths']['natural'])

    def test_horizons(self):
        path = dict(meals=[[1,0],[8,1],[9,2],[32,3]])
        self.assertEqual([score(path,k) for k in ('by4','by8','by32')],[1,2,4])
