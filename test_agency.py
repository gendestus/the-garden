import copy
import unittest
from agency import resolve

class TestResolve(unittest.TestCase):
    def test_contention_first_giver_wins(self):
        pos = {'A': (0, 0), 'B': (1, 0), 'C': (2, 0)}
        carried, ground = resolve(pos, {'A': 1, 'B': 1, 'C': 1}, {}, {'A': ('give', 'B'), 'C': ('give', 'B')}, ['A', 'B', 'C'], 2)
        self.assertEqual(carried, {'A': 0, 'B': 2, 'C': 1})
        self.assertEqual(ground, {})

    def test_priority_reversal(self):
        pos = {'A': (0, 0), 'B': (1, 0), 'C': (2, 0)}
        carried, ground = resolve(pos, {'A': 1, 'B': 1, 'C': 1}, {}, {'A': ('give', 'B'), 'C': ('give', 'B')}, ['C', 'B', 'A'], 2)
        self.assertEqual(carried, {'A': 1, 'B': 2, 'C': 0})
        self.assertEqual(ground, {})

    def test_take_gift_contention(self):
        pos = {'G': (0, 0), 'R': (1, 0)}
        carried, ground = resolve(pos, {'G': 1, 'R': 1}, {(1, 0): 1}, {'G': ('give', 'R'), 'R': ('take',)}, ['G', 'R'], 2)
        self.assertEqual(carried, {'G': 0, 'R': 2})
        self.assertEqual(ground, {(1, 0): 1})
        carried, ground = resolve(pos, {'G': 1, 'R': 1}, {(1, 0): 1}, {'G': ('give', 'R'), 'R': ('take',)}, ['R', 'G'], 2)
        self.assertEqual(carried, {'G': 1, 'R': 2})
        self.assertEqual(ground, {})

    def test_conservation(self):
        pos = {'A': (0, 0), 'B': (3, 0), 'C': (5, 0), 'D': (6, 0)}
        carried, ground = resolve(pos, {'A': 1, 'B': 0, 'C': 1, 'D': 0}, {(3, 0): 2}, {'A': ('drop',), 'B': ('take',), 'C': ('give', 'D')}, ['A', 'B', 'C', 'D'], 2)
        self.assertEqual(carried, {'A': 0, 'B': 1, 'C': 0, 'D': 1})
        self.assertEqual(ground, {(0, 0): 1, (3, 0): 1})
        self.assertEqual(sum(carried.values()) + sum(ground.values()), 4)

    def test_immutability(self):
        pos = {'A': (0, 0), 'B': (1, 0)}
        carried0 = {'A': 1, 'B': 0}
        ground0 = {(1, 0): 1}
        actions = {'A': ('give', 'B'), 'B': ('take',)}
        priority = ['A', 'B']
        snapshot = copy.deepcopy((pos, carried0, ground0, actions, priority))
        carried, ground = resolve(pos, carried0, ground0, actions, priority, 2)
        self.assertEqual((pos, carried0, ground0, actions, priority), snapshot)
        self.assertIsNot(carried, carried0)
        self.assertIsNot(ground, ground0)

    def test_failed_same_step_pass_through(self):
        pos = {'B': (0, 0), 'A': (1, 0), 'C': (2, 0)}
        carried, ground = resolve(pos, {'B': 1, 'A': 0, 'C': 0}, {}, {'B': ('give', 'A'), 'A': ('give', 'C')}, ['B', 'A', 'C'], 2)
        self.assertEqual(carried, {'B': 0, 'A': 1, 'C': 0})
        self.assertEqual(ground, {})

    def test_full_outgoing_agent(self):
        pos = {'A': (0, 0), 'B': (1, 0)}
        carried, ground = resolve(pos, {'A': 2, 'B': 1}, {}, {'A': ('drop',), 'B': ('give', 'A')}, ['A', 'B'], 2)
        self.assertEqual(carried, {'A': 1, 'B': 1})
        self.assertEqual(ground, {(0, 0): 1})

    def test_invalid_actions_do_nothing(self):
        pos = {'A': (0, 0), 'B': (1, 1), 'C': (2, 0)}
        carried, ground = resolve(pos, {'A': 1, 'B': 0, 'C': 0}, {}, {'A': ('give', 'B'), 'B': ('give', 'B'), 'C': ('give', 'X')}, ['A', 'B', 'C'], 2)
        self.assertEqual(carried, {'A': 1, 'B': 0, 'C': 0})
        self.assertEqual(ground, {})

if __name__ == '__main__':
    unittest.main()
