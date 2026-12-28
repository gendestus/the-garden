import copy
import inspect
import unittest

from colony import Colony
from ecology import Ecology

VERBS = ["wait", "take", "drop", "eat", "move", "give", "bud"]


def set_bias(colony, pid, verb, index=0, value=100.0):
    for name in VERBS:
        colony.genes[pid][name] = [0.0] * 8
    colony.genes[pid][verb][index] = value


class TestColony(unittest.TestCase):
    def test_init_genes_shape_order_and_reproducibility(self):
        def build(seed):
            eco = Ecology(1, {(0, 0): "plain", (1, 0): "plain"}, {}, 2)
            eco.spawn((0, 0), energy=8)
            eco.spawn((1, 0), energy=8)
            return Colony(eco, seed=seed)
        first = build(7)
        second = build(7)
        other = build(8)
        self.assertEqual(list(first.genes), ["p1", "p2"])
        self.assertEqual(list(first.genes["p1"]), VERBS)
        for genome in first.genes.values():
            for weights in genome.values():
                self.assertEqual(len(weights), 8)
                self.assertTrue(all(-1 <= value <= 1 for value in weights))
        self.assertEqual(first.genes, second.genes)
        self.assertNotEqual(first.genes, other.genes)

    def test_choose_biased_wait(self):
        eco = Ecology(1, {(0, 0): "plain"}, {}, 2)
        pid = eco.spawn((0, 0), energy=8)
        colony = Colony(eco, seed=1)
        set_bias(colony, pid, "wait")
        self.assertEqual(colony.choose(pid), ("wait",))

    def test_choose_move_to_spring_by_feature(self):
        terrain = {(0, 0): "plain", (1, 0): "spring", (0, 1): "plain", (-1, 0): "plain", (0, -1): "plain"}
        eco = Ecology(1, terrain, {}, 2)
        pid = eco.spawn((0, 0), energy=8)
        colony = Colony(eco, seed=2)
        set_bias(colony, pid, "move", index=7)
        self.assertEqual(colony.choose(pid), ("move", 1, 0))

    def test_choose_give_by_neighbor_inventory(self):
        eco = Ecology(1, {(0, 0): "plain", (1, 0): "plain"}, {}, 2)
        pid = eco.spawn((0, 0), energy=8)
        neighbor = eco.spawn((1, 0), energy=8, units=1)
        colony = Colony(eco, seed=3)
        set_bias(colony, pid, "give", index=6)
        self.assertEqual(colony.choose(pid), ("give", neighbor))

    def test_choose_does_not_filter_take(self):
        eco = Ecology(1, {(0, 0): "plain"}, {}, 2)
        pid = eco.spawn((0, 0), energy=1, units=2)
        colony = Colony(eco, seed=4)
        set_bias(colony, pid, "take")
        self.assertEqual(colony.choose(pid), ("take",))

    def test_step_birth_mutates_only_child_genome(self):
        eco = Ecology(1, {(0, 0): "plain", (1, 0): "plain"}, {}, 2)
        pid = eco.spawn((0, 0), energy=16)
        colony = Colony(eco, seed=5)
        set_bias(colony, pid, "bud")
        parent_before = copy.deepcopy(colony.genes[pid])
        self.assertEqual(list(inspect.signature(Colony.step).parameters), ["self"])
        colony.step()
        births = eco.world.history[-1]["births"]
        self.assertEqual(len(births), 1)
        child = births[0]
        self.assertEqual(colony.genes[pid], parent_before)
        self.assertIn(child, colony.genes)
        for verb in VERBS:
            for before, after in zip(parent_before[verb], colony.genes[child][verb]):
                self.assertNotEqual(before, after)
                self.assertLess(abs(after - before), 0.6)

    def test_growth_every_eighth_tick_only_empty_springs(self):
        eco = Ecology(1, {(0, 0): "plain", (1, 0): "spring"}, {}, 2)
        pid = eco.spawn((0, 0), energy=100)
        colony = Colony(eco, seed=6)
        set_bias(colony, pid, "wait")
        for _ in range(7):
            colony.step()
            self.assertEqual(eco.world.history[-1]["grown"], 0)
        colony.step()
        self.assertEqual(eco.world.history[-1]["grown"], 1)
        self.assertEqual(eco.world.ground[(1, 0)], 1)
        for _ in range(8):
            colony.step()
        self.assertEqual(eco.world.history[-1]["grown"], 0)

    def test_dump_load_fork_preserve_future_and_grown(self):
        eco = Ecology(1, {(0, 0): "plain", (1, 0): "spring"}, {}, 2)
        pid = eco.spawn((0, 0), energy=100)
        colony = Colony(eco, seed=9)
        set_bias(colony, pid, "wait")
        for _ in range(8):
            colony.step()
        text = colony.dump()
        self.assertEqual(colony.dump(), text)
        loaded = Colony.load(text)
        forked = colony.fork()
        self.assertEqual(loaded.dump(), text)
        self.assertEqual(forked.dump(), text)
        self.assertEqual([h.get("grown") for h in loaded.eco.world.history], [0] * 7 + [1])
        colony.step()
        loaded.step()
        forked.step()
        self.assertEqual(colony.dump(), loaded.dump())
        self.assertEqual(colony.dump(), forked.dump())


if __name__ == "__main__":
    unittest.main()
