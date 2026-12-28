"""Portable numeric snapshot of a batch between ticks. Never load pickle."""
import os
from pathlib import Path
import tempfile
import numpy as np
from .batch import Batch

COUNTERS = ('births','occupancy','decisions')


def save(path,batch,seeds):
    path = Path(path)
    if len(seeds)!=batch.b:
        raise ValueError('Need one stream per world')
    data = batch.export()
    data.update({k:batch.host(getattr(batch,k)) for k in COUNTERS})
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as f:
        try:
            np.savez(f,version=1,seeds=seeds,tick=batch.tick,**data)
            f.flush()
            os.fsync(f.fileno())
            os.replace(f.name,path)
        finally:
            Path(f.name).unlink(missing_ok=True)


def restore(path,device='numpy'):
    with np.load(path,allow_pickle=False) as f:
        if int(f['version'])!=1:
            raise ValueError('Unknown batch format')
        keys = set(f.files)-set(COUNTERS)-{'version','tick','seeds'}
        batch = Batch({k:f[k] for k in keys},device,int(f['tick']))
        for k in COUNTERS:
            setattr(batch,k,batch.array(f[k]))
        return batch,f['seeds'].tolist()
