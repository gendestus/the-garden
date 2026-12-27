"""Rebuild G010 regional estimates from the published island census."""
import csv
from pathlib import Path

import numpy as np
from scipy.stats import t


def audit(root=Path('artifacts/G010')):
    def read(name):
        with (root/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    rows = read('census.csv')
    fields = list(rows[0])[5:]
    arms = ['local','relay']
    data = np.full((8,2,4,48,4,len(fields)),np.nan)
    for r in rows:
        s = range(3401,3409).index(int(r['seed']))
        j = arms.index(r['mode'])
        k = range(512,2049,512).index(int(r['tick']))
        i = range(48).index(int(r['region']))
        a = range(4).index(int(r['island']))
        v = data[s,j,k,i,a]
        if np.isfinite(v).any():
            raise ValueError('Duplicate record')
        v[:] = [float(r[f]) for f in fields]
        n,p,_,events,fees,stored,used,inward,outward,balance = v
        if (n>0,events*2,stored+inward-used-outward)!=(p,fees,balance) or (not j and inward+outward):
            raise ValueError('Invalid accounting')
    if not np.isfinite(data).all() or data.min()<0:
        raise ValueError('Missing or invalid census')
    rings = data.sum(4)
    np.testing.assert_array_equal(rings[...,7],rings[...,8])
    final = rings[:,:,-1]
    regions = read('regions.csv')
    if len(regions)!=768:
        raise ValueError('Missing regions')
    for (s,j,i),r in zip(np.ndindex(final.shape[:3]),regions):
        if (int(r['seed']),r['mode'],int(r['region']))!=(3401+s,arms[j],i):
            raise ValueError('Unexpected region')
        np.testing.assert_array_equal(final[s,j,i],[float(r[f]) for f in fields])
    x,y = final[:,:, :,1].transpose(1,0,2)
    d = (y-x).mean(0)
    h = t.ppf(.975,47)*d.std(ddof=1)/np.sqrt(48)
    estimate = [x.mean(),y.mean(),d.mean(),d.mean()-h,d.mean()+h]
    row, = read('contrast.csv')
    np.testing.assert_allclose(estimate,list(map(float,row.values())),rtol=0,atol=1e-12)
    print('local, relay, change and interval',np.array(estimate))
    for label,delta in [('regions',y-x),('islands',data[:,1,-1,:,:,1]-data[:,0,-1,:,:,1])]:
        print(label,'gain, loss, tie',sum((delta.ravel()>0)),sum(delta.ravel()<0),sum(delta.ravel()==0))
    print('totals by arm',fields,final.sum((0,2)))
    return data


if __name__=='__main__':
    audit()
