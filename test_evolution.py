import copy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import evolution as e
from common_garden import SOURCES, summarize
from hopper.acceptance_transplant import Contract as Contract
from transplant import observe


class Training(unittest.TestCase):
    def test_shortcut(self):
        for seed in range(81,90):
            g = e.initialize(100+seed)['selected'][0]
            self.assertEqual(e.score(seed,g),observe(seed,g)['lineage_ticks'])

    def test_matched_drift(self):
        with patch.object(e,'score',return_value=1),patch.object(e,'SIGMA',0):
            state = e.initialize(100)
            e.advance(state,100)
            def counts(key):
                from collections import Counter
                return sorted(Counter(g['wait'][0] for g in state[key]).values())
            self.assertEqual(counts('selected'),counts('neutral'))
        with patch.object(e,'score',return_value=1):
            state = e.initialize(100)
            state['selected'] = state['neutral'] = [state['selected'][0]]*e.SIZE
            original = copy.deepcopy(state['selected'])
            e.advance(state,100)
            self.assertEqual(state['selected'],state['neutral'])
            self.assertNotEqual(state['selected'],original)

    def test_restart(self):
        with TemporaryDirectory() as tmp, patch.multiple(e,SIZE=3,HORIZON=8,CHECKS=(0,4)):
            root = Path(tmp)
            e.worker((100,root))
            with patch.object(e,'CHECKS',(0,4,8)):
                resumed = e.worker((100,root))
                with TemporaryDirectory() as other:
                    self.assertEqual(resumed,e.worker((100,Path(other))))

    def test_unit_of_analysis(self):
        with patch.multiple(e,SIZE=3,REPS=2,CHECKS=(0,1)):
            curve = [[r,g,0,2000000+10*r+j,1+r*g,1]
                     for r in range(2) for g in range(2) for j in range(8)]
            last = e.summarize(curve)[-1]
            self.assertEqual(last[3],.5)
            self.assertLess(last[4],-5)
            with self.assertRaises(ValueError):
                e.summarize(curve[:-1])

    def test_a007_average_within_map(self):
        blocks = []
        for seed in (81,82):
            rows = [dict(seed=seed,source=s,role=role,lineage_ticks=n)
                    for s in SOURCES for role,n in [('ancestor',1),('descendant',seed-80)]]
            blocks.append(rows+[dict(seed=seed,source='local',role='untreated',lineage_ticks=20)])
        _,summary = summarize(blocks)
        self.assertEqual(summary['n'],2)
        self.assertEqual(summary['difference'],.5)
