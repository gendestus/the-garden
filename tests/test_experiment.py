import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from garden.archive import replay, run
from garden.minds import Forager
from garden.witness import CONTACT, EAST, WEST, Control, assay, broadcast, receive, report
from garden.world import Intent, found


class Transmission(unittest.TestCase):
    def test_positive_and_negative_controls(self):
        for remember, counts in ((True, [4, 2, 2, 0]), (False, [2, 2, 2, 2])):
            data = report(assay(Control(remember), pairs=2, seed=14))
            names = ["intact", "muted", "independent", "opposite"]
            self.assertEqual([data["arms"][k]["correct"] for k in names], counts)
            self.assertTrue(all(row["choice"] is not None for row in data["trials"]))

    def test_no_other_route_for_answer(self):
        class Spy(Control):
            def __init__(self):
                super().__init__()
                self.observations = []

            def decide(self, views, memories, rngs):
                self.observations.extend(views)
                return super().decide(views, memories, rngs)

        stream = broadcast(42, WEST, Control())
        self.assertEqual(stream, (2,) * CONTACT)
        a, b = Spy(), Spy()
        self.assertEqual(receive(42, EAST, a, stream), WEST)
        self.assertEqual(receive(42, WEST, b, stream), WEST)
        self.assertEqual(a.observations, b.observations)
        self.assertEqual(a.observations[-1].pulse, 0)
        self.assertEqual(len(a.observations), CONTACT + 1 + 32 + 1)

    def test_nonchoice_is_failure(self):
        class Silent:
            def decide(self, views, memories, rngs):
                return [(Intent(), None) for _ in views]
        results = report(assay(Silent(), pairs=1))
        for arm in results["arms"].values():
            self.assertEqual(arm, dict(total=2, correct=0, nonchoices=2))


class History(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.path = Path(d.name) / "world.jsonl"

    def test_unchanged_by_recording(self):
        a = run(found(5), Forager(), 100)
        b = run(found(5), Forager(), 100, self.path)
        self.assertEqual(a, b)
        self.assertEqual(a, replay(self.path))
        with self.assertRaises(FileExistsError):
            run(found(1), Forager(), 0, self.path)
        self.assertEqual(a, replay(self.path))

    def test_tampered_or_incomplete_history(self):
        run(found(7), Forager(), 4, self.path)
        lines = self.path.read_text().splitlines()
        self.path.write_text("\n".join(lines[:-1]))
        with self.assertRaises(ValueError):
            replay(self.path)
        row = json.loads(lines[2])
        row["events"]["deaths"] = [-1]
        lines[2] = json.dumps(row)
        self.path.write_text("\n".join(lines))
        with self.assertRaisesRegex(ValueError, "tick 2"):
            replay(self.path)

    def test_interrupted_recording(self):
        with patch("garden.archive.step", side_effect=RuntimeError("injected")):
            with self.assertRaises(RuntimeError):
                run(found(0), Forager(), 1, self.path)
        self.assertEqual(list(self.path.parent.iterdir()), [])
