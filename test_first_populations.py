import unittest
from first_populations import founders, observe, withheld, advance


class PilotTests(unittest.TestCase):
    def test_first_changed_recipient(self):
        c = founders(5001)
        advance(c,12)
        snapshot = c.dump()
        h = advance(c,len(c.eco.energy))
        self.assertEqual(h['events']['p10']['intent'],('give','p13'))
        self.assertTrue(h['events']['p10']['success'])
        self.assertEqual(withheld(snapshot,'p10','p13',h),9)
        while c.eco.world.tick<17:
            c.step()
        self.assertEqual(c.eco.world.people['p13']['died'],17)

    def test_saved_world_replay(self):
        from pathlib import Path
        from colony import Colony
        for seed in (5010,5034):
            text = Path(f'artifacts/A005-pilot/inherited-{seed}.json').read_text().strip()
            c = founders(seed)
            for _ in range(256):
                c.step()
            restored = Colony.load(text)
            self.assertEqual(c.eco.world.history,restored.eco.world.history)
            self.assertEqual(c.genes,restored.genes)
            for _ in range(4):
                c.step()
                restored.step()
            self.assertEqual(c.dump(),restored.dump())

    def test_control(self):
        row,pair = observe(5000,'uniform')
        self.assertIsNone(pair)
        self.assertLessEqual(row['gifts'],row['feasible'])
        self.assertLessEqual(row['attempts'],row['opportunities'])
