import unittest
import numpy as np

from garden_agency.batch import Batch, N, draws, initial
from garden_agency.verify import check, verify, restart


class Parity(unittest.TestCase):
    def test_reference(self):
        self.assertGreater(verify('numpy')['births'],0)

    def test_checkpoint(self):
        restart('numpy')

    def test_slot_contention(self):
        seeds = list(range(91020,91036))
        state = initial(seeds)
        # 95 residents. Two buds compete for the one birth slot. Each
        # contested cell also has a mover with a later or earlier rank.
        state['pos'][:] = np.arange(N)
        state['pos'][:,[1,5]] = [101,105]
        state['energy'][:,:95] = 32
        state['identity'][:,:95] = state['family'][:,:95] = np.arange(1,96)
        state['serial'][:] = 95
        forced = np.zeros_like(state['energy'])
        forced[:,[0,2,4,6]] = [9,13,9,13]
        ref = check(state,seeds,'numpy',1,forced)
        self.assertEqual(ref.births.max(),1)
        self.assertEqual(ref.births.min(),0)

    def test_empty(self):
        state = initial([92999])
        state['energy'].fill(0)
        state['pack'].fill(0)
        check(state,[92999],'numpy',8)

    def test_energy_and_accounting(self):
        seeds = [91400,91401,91402]
        b = Batch(initial(seeds))
        def budget():
            return b.s['energy'].sum(1)+8*(b.s['pack'].sum(1)+b.s['ground'].sum(1))
        for t in range(64):
            before = budget()
            live = (b.s['energy']>0).sum(1)
            _,_,dead,child,_ = b.step(draws(seeds,t))
            change = budget()-before+live
            if (t+1)%8:
                np.testing.assert_array_equal(change,0)
            else:
                self.assertTrue(((change>=0)&(change<=4096)&(change%8==0)).all())
            np.testing.assert_array_equal(live+child.sum(1)-dead.sum(1),(b.s['energy']>0).sum(1))
            self.assertTrue(((b.s['pack']>=0)&(b.s['pack']<=2)).all())
            self.assertTrue((b.s['ground']>=0).all())

    def test_cuda_if_available(self):
        try:
            import torch
        except ImportError:
            self.skipTest('PyTorch unavailable')
        if not torch.cuda.is_available():
            self.skipTest('CUDA unavailable')
        verify('cuda')
        restart('cuda')
