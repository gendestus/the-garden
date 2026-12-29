import importlib.util
import unittest

from garden.minds import decide
from garden.world import found


@unittest.skipUnless(importlib.util.find_spec("torch"), "optional torch dependency")
class Neural(unittest.TestCase):
    def check_device(self, device):
        import torch
        from garden.neural import Brain, FrozenMind

        with torch.random.fork_rng(devices=[]):
            torch.random.default_generator.manual_seed(91)
            brain = Brain(16)
            mind = FrozenMind(brain, device)
        self.assertTrue(all(not p.requires_grad for p in mind.model.parameters()))
        before = {k: v.clone() for k, v in mind.model.state_dict().items()}
        w = found(7, founders=3)
        acts, memory = decide(w, mind, {})
        self.assertEqual(acts, decide(w, mind, {})[0])
        altered = {1: memory[1] + 10}
        _, other = decide(w, mind, altered)
        self.assertFalse(torch.equal(memory[1], other[1]))
        for i in (2, 3):
            torch.testing.assert_close(memory[i], other[i])
        for k, v in mind.model.state_dict().items():
            self.assertTrue(torch.equal(before[k], v))

    def test_cpu(self):
        self.check_device("cpu")

    def test_cuda(self):
        import torch
        if not torch.cuda.is_available():
            self.skipTest("no CUDA")
        self.check_device("cuda")
