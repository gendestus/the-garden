"""Development-only parity and checkpoint fixtures."""
import numpy as np
from .batch import Batch, N, draws, initial
from .reference import Reference


def check(state,seeds,device,steps,forced=None):
    ref = Reference(state)
    batch = Batch(state,device)
    for t in range(steps):
        noise = draws(seeds,t)
        expected = ref.step(noise,forced)
        events = batch.step(noise,forced)
        for key,a,b in zip(('action','success','death','birth','parent'),expected,events):
            np.testing.assert_array_equal(a,batch.host(b),err_msg=f'{key} at {t}')
        for k,v in batch.export().items():
            np.testing.assert_array_equal(ref.s[k],v,err_msg=f'{k} at {t}')
        if t==steps//2:
            batch = Batch(batch.export(),device,batch.tick)
    return ref


def verify(device):
    seeds = [90401,90402,90403]
    ref = check(initial(seeds),seeds,device,48)
    # Two inventory spaces, gifts from opposite neighbors, and competing take.
    state = initial(seeds)
    state['pos'][:] = np.arange(N)
    state['pack'][:,1] = [0,1,2]
    state['ground'][:,1] = 1
    state['energy'][:,4] = 1
    forced = np.zeros_like(state['energy'])
    forced[:,[0,1,2,4]] = [8,1,14,4]
    check(state,seeds,device,1,forced)
    # No free resident slots. A rejected bud must not obstruct a valid move.
    state['energy'][:] = 32
    state['identity'][:] = state['family'][:] = np.arange(1,N+1)
    state['serial'][:] = N
    state['pos'][:,1] = 100
    forced.fill(0)
    forced[:,0],forced[:,2] = 9,13
    full = check(state,seeds,device,1,forced)
    np.testing.assert_array_equal(full.s['pos'][:,2],1)
    return dict(reference_steps=50,worlds=len(seeds),births=int(ref.births.sum()),
                decisions=int(ref.decisions.sum()))


def restart(device):
    from pathlib import Path
    from tempfile import TemporaryDirectory
    from .checkpoint import restore, save, COUNTERS
    seeds = [91012,91013]
    a = Batch(initial(seeds),device)
    for t in range(13):
        a.step(draws(seeds,t))
    with TemporaryDirectory() as d:
        path = Path(d)/'checkpoint.npz'
        save(path,a,seeds)
        b,restored = restore(path,device)
    for _ in range(10):
        a.step(draws(seeds,a.tick))
        b.step(draws(restored,b.tick))
    for k,v in a.export().items():
        np.testing.assert_array_equal(v,b.export()[k])
    for k in COUNTERS:
        np.testing.assert_array_equal(a.host(getattr(a,k)),b.host(getattr(b,k)))
