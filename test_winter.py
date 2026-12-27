import tempfile
import unittest
from pathlib import Path

import numpy as np

from island_policy import initialize
from winter import LAYOUTS, LEVELS, PRICES, landscape, prediction, rollout
from winter_study import ecology, train


class WinterTests(unittest.TestCase):
    def test_nested_sites_and_matched_spawns(self):
        first = landscape(4,37,2,0,6,'dispersed')
        distances = []
        for layout in LAYOUTS:
            previous = None
            for n in LEVELS:
                w = landscape(4,37,2,0,n,layout)
                np.testing.assert_array_equal(first.pos,w.pos)
                for ids in np.concatenate([w.flat(w.pos),w.site_idx],axis=1):
                    self.assertEqual(len(np.unique(ids)),16+n)
                if previous is not None:
                    np.testing.assert_array_equal(w.sites[:,:len(previous[0])],previous)
                previous = w.sites
            d = abs(w.sites[:,:,None]-w.sites[:,None,:]).sum(-1)
            distances.append(np.sort(d,axis=2)[:,:,1].mean())
        self.assertLess(distances[1],distances[0])

    def test_price_preserved(self):
        for price in PRICES:
            for channel in ('vocal','cut','scrambled'):
                w = landscape(2,31,2,0,12,'dispersed')
                marks = np.ones_like(w.energy)
                w.step(0*marks,marks,channel,price=price)
                np.testing.assert_array_equal(w.energy,63-price)
                np.testing.assert_array_equal(w.stats['cost'],16*price)

    def test_diagnostic_replays(self):
        # No sensor coefficients. Removing observations cannot affect decisions.
        weights = initialize(37)['x']*0
        args = (3,6,'clustered',.25,weights)
        w, _, audit, _ = rollout(37,*args,mode='audit')
        normal = rollout(37,*args)[0]
        self.assertGreater(audit.stats['hearing'].sum(),0)
        np.testing.assert_array_equal(w.lifetime, normal.lifetime)
        np.testing.assert_array_equal(audit.stats['changed_action'],0)
        np.testing.assert_array_equal(audit.stats['approached'],audit.stats['hidden_approach'])
        np.testing.assert_array_equal(audit.hist[:,:,0].sum(1),w.stats['decisions'])
        replay, _, _, counter = rollout(37,*args,mode='omit',sample=audit.sample)
        np.testing.assert_array_equal(w.lifetime,replay.lifetime)
        np.testing.assert_array_equal(audit.sample[:,3],counter)

    def test_held_out_prediction(self):
        hist = np.zeros((4,9,3))
        self.assertIsNone(prediction(hist,1,True))
        hist[:,1] = [10,0,20]
        hist[:,2] = [10,10,20]
        self.assertGreater(prediction(hist,1,True),.2)
        self.assertEqual(prediction(hist,2,True),0)
        hist[1::2,1:3,1] = [10,0]
        self.assertLess(prediction(hist,1,True),0)

    def test_resume(self):
        key = (31,6,'dispersed',.25)
        with tempfile.TemporaryDirectory() as tmp:
            train(key,1,Path(tmp))
            continued, resumed_log = train(key,2,Path(tmp))
            original, first_log = train(key,2,None)
            np.testing.assert_array_equal(original,continued)
            self.assertEqual(str(resumed_log),str(first_log))

    def test_effect_direction(self):
        rows = [dict(seed=1,layout=p,sites=n,delivery=2*(n==12)+(p=='clustered'),
                     visibility=0) for n in LEVELS for p in LAYOUTS]
        first, second = ecology(rows,[1])
        self.assertAlmostEqual(first['cluster_minus_dispersed'],1)
        self.assertAlmostEqual(first['middle_minus_extremes'],2)
        self.assertEqual(second['layout_sd'],0)
