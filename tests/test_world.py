import unittest
from dataclasses import replace
from random import Random

from garden.minds import observe, surviving_memory
from garden.world import Body, Intent, Rules, Verb, World, found, step


def scene(*bodies, capacity=8, lifespan=20, ground=None):
    return World(Rules(side=5, capacity=capacity, lifespan=lifespan), 7,
                 dict(enumerate(bodies, 1)), ground or {}, next_id=len(bodies)+1)


class Physics(unittest.TestCase):
    def test_order_invariance_and_contested_birth(self):
        w = scene(Body((1, 1)), Body((3, 1)), capacity=3)
        actions = {1: Intent(Verb.BUD, 1), 2: Intent(Verb.BUD, 3)}
        after, events = step(w, actions)
        reverse = replace(w, bodies=dict(reversed(w.bodies.items())))
        self.assertEqual((after, events), step(reverse, dict(reversed(actions.items()))))
        self.assertEqual(after.bodies[3], Body((2, 1), 8, 0))
        self.assertEqual(sorted(after.bodies[i].energy for i in (1, 2)), [23, 31])
        self.assertEqual(len(events.births), 1)
        self.assertEqual(w.bodies[1].energy, 32)

    def test_cap_rejects_bud_but_move_still_wins(self):
        w = scene(Body((1, 1)), Body((3, 1)), capacity=2)
        after, events = step(w, {1: Intent(Verb.BUD, 1), 2: Intent(Verb.MOVE, 3)})
        self.assertEqual(events.births, {})
        self.assertEqual(after.bodies[2].cell, (2, 1))
        self.assertEqual(after.bodies[1].energy, 31)

    def test_give_and_take_share_capacity(self):
        w = scene(Body((0, 0)), Body((1, 0)), ground={(1, 0): 1})
        after, events = step(w, {1: Intent(Verb.GIVE, 1), 2: Intent(Verb.TAKE)})
        self.assertEqual(after.bodies[2].pack, 2)
        self.assertEqual(len(events.succeeded), 1)
        self.assertEqual(after.bodies[1].pack + sum(after.ground.values()), 1)

    def test_aging_death_releases_food_but_not_memory(self):
        w = scene(Body((2, 1), age=19), Body((3, 3)))
        after, events = step(w, {1: Intent(Verb.BUD, 1), 2: Intent()})
        self.assertEqual(events.births, {3: 1})
        self.assertEqual(events.deaths, (1,))
        self.assertEqual(events.deposits, (((2, 1), 1, "death"),))
        self.assertEqual(surviving_memory({1: "secret", 2: "kept"}, after), {2: "kept"})

    def test_same_visible_food_different_provenance(self):
        a = scene(Body((1, 1), energy=1))
        dropped, x = step(a, {1: Intent(Verb.DROP)})
        spilled, y = step(a, {1: Intent()})
        self.assertEqual(dropped, spilled)
        self.assertNotEqual(x.deposits, y.deposits)

    def test_marks_and_ecology_outlive_inhabitants(self):
        w = scene(Body((2, 1), energy=1, pack=0))
        w = replace(w, springs=frozenset({(0, 0)}))
        w, _ = step(w, {1: Intent(Verb.MARK)})
        for _ in range(7):
            w, _ = step(w, {})
        self.assertFalse(w.bodies)
        self.assertEqual(w.marks, {(2, 1)})
        self.assertEqual(w.ground, {(0, 0): 1})

    def test_sound_delay_collision_and_range(self):
        w = scene(Body((0, 0)), Body((1, 0)), Body((2, 0)), Body((4, 4)))
        a = dict.fromkeys(w.bodies, Intent())
        a[1] = Intent(signal=3)
        after, _ = step(w, a)
        self.assertEqual(w.bodies[2].heard, 0)
        self.assertEqual(after.bodies[2].heard, 3)
        self.assertEqual(after.bodies[4].heard, 0)
        self.assertEqual(after.bodies[1].energy, 30)
        a[3] = Intent(signal=2)
        self.assertEqual(step(w, a)[0].bodies[2].heard, 0)

    def test_invisible_state_and_identity(self):
        w = scene(Body((0, 0)))
        other = replace(w, bodies={99: w.bodies[1]}, seed=22, next_id=100,
                        ground={(4, 4): 1}, marks=frozenset({(2, 0)}))
        self.assertEqual(observe(w, w.bodies[1]), observe(other, other.bodies[99]))

    def test_reject_bad_intents(self):
        for args in ((Verb.MOVE, -1), (Verb.EAT, 1, 5), (99, 0)):
            with self.assertRaises(ValueError):
                Intent(*args)
        with self.assertRaises(ValueError):
            step(scene(Body((0, 0))), {})

    def test_energy_conservation_without_regrowth_or_aging(self):
        def energy(w):
            return sum(b.energy+8*b.pack for b in w.bodies.values()) + 8*sum(w.ground.values())
        rng = Random(22)
        w = found(4, rules=Rules(refill=999))
        for _ in range(80):
            actions = {i: Intent(rng.choice(list(Verb)), rng.randrange(4)) for i in w.bodies}
            after, _ = step(w, actions)
            self.assertEqual(energy(w) - len(actions), energy(after))
            w = after
