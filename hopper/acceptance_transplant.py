"""A007 director checks. Development seeds only."""
import copy
import unittest

from first_populations import founders
from transplant import observe, plant


class Contract(unittest.TestCase):
    def test_copy(self):
        donor = founders(81).genes['p4']
        c = plant(82,donor)
        expected = founders(82)
        expected.genes['p1'] = copy.deepcopy(donor)
        donor['eat'][2] = 999
        self.assertEqual(c.dump(),expected.dump())

    def test_identity(self):
        self.assertEqual(plant(83,None).dump(),founders(83).dump())

    def test_zero(self):
        self.assertEqual(observe(84,None,0),dict(seed=84,stop=0,alive=12,
                         lineage_ticks=0,descendants=0,remaining=1))

    def test_first_step(self):
        genome = founders(85).genes['p1']
        genome['wait'][0] = 1000
        result = observe(85,genome,1)
        self.assertEqual((result['lineage_ticks'],result['descendants'],result['remaining']),(1,0,1))

    def test_retrospective_ledger(self):
        for seed in range(86,90):
            c = founders(seed)
            donor = founders(81).genes['p3']
            c.genes['p1'] = copy.deepcopy(donor)
            for _ in range(32):
                if not any(p['died'] is None for p in c.eco.world.people.values()):
                    break
                c.step()
            w = c.eco.world
            family = []
            for i,p in w.people.items():
                while w.people[i]['parents']:
                    i = w.people[i]['parents'][0]
                if i=='p1':
                    family.append(p)
            ticks = sum((p['died'] or w.tick)-p['born'] for p in family)
            self.assertEqual(observe(seed,donor,32),dict(seed=seed,stop=w.tick,
                alive=sum(p['died'] is None for p in w.people.values()),
                lineage_ticks=ticks,descendants=len(family)-1,
                remaining=sum(p['died'] is None for p in family)))
