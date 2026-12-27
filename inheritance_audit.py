"""Check G009 from island records, without importing the simulator."""
import csv
from pathlib import Path

import numpy as np
from scipy.stats import t


def audit(root=Path('artifacts/G009')):
    def read(name):
        with (root/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    rows = read('census.csv')
    fields = list(rows[0])[5:]
    data = np.full((4,8,4,96,len(fields)),np.nan)
    arms = [('evolve',2),('evolve',0),('evolve',8),('fixed',2)]
    for r in rows:
        cost = int(r['cost'])
        arm = arms.index((r['mode'],cost))
        tick = [512,1024,1536,2048].index(int(r['tick']))
        s = list(range(3401,3409)).index(int(r['seed']))
        i = list(range(96)).index(int(r['island']))
        v = data[arm,s,tick,i]
        if np.isfinite(v).any():
            raise ValueError('Duplicate island census')
        v[:] = [float(r[k]) for k in fields]
        a,b,g,n,p,_,events,fees,stored,used,balance = v
        if (a-b,n>0,events*cost,stored-used)!=(16*g,p,fees,balance):
            raise ValueError('Inconsistent census')
        if not 0<=min(a,b)<=max(a,b)<=n<=16 or (arm==3 and (a!=n/2 or b!=a)):
            raise ValueError('Invalid probability totals')
    if not np.isfinite(data).all():
        raise ValueError('Incomplete census')
    pops = read('populations.csv')
    estimates = read('contrasts.csv')
    if len(pops)!=32 or len(estimates)!=4:
        raise ValueError('Missing summary')
    for j,arm in enumerate(arms):
        x = data[j,:,-1]
        for s in range(8):
            row = pops[4*s+j]
            if (int(row['seed']),row['mode'],int(row['cost']))!=(3401+s,*arm):
                raise ValueError('Unexpected population')
            np.testing.assert_allclose(x[s].mean(0),[float(row[k]) for k in fields],rtol=0,atol=1e-10)
        a,b,n,p = x.sum((0,1))[[0,1,3,4]]
        scores = (x[:,:,0]-x[:,:,1]).mean(0)/16
        m = scores.mean()
        h = t.ppf(.975,95)*scores.std(ddof=1)/np.sqrt(96)
        row = estimates[j]
        if (row['mode'],int(row['cost']))!=arm:
            raise ValueError('Unexpected contrast')
        np.testing.assert_allclose([m,m-h,m+h,n/768,p/768],
                                   list(map(float,list(row.values())[2:])),rtol=0,atol=1e-10)
        print(arm,a,b,n,p,m,m-h,m+h,'positive controllers',sum(x[:,:,2].mean(1)>0))
        print('empty with stock',np.count_nonzero((x[:,:,4]==0) & (x[:,:,10]>0)))
        print('remaining stock on empty and occupied islands',
              [x[:,:,10][x[:,:,4]==k].sum() for k in (0,1)])


if __name__=='__main__':
    audit()
