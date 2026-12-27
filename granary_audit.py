"""Rebuild G007 tables and check the energy ledger."""
import csv
from itertools import combinations_with_replacement
from pathlib import Path

import numpy as np
from scipy.stats import t


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    rows = read('census.csv')
    fields = list(rows[0])[5:]
    pairs = list(combinations_with_replacement(range(3401,3409),2))
    arms = ['discard','keep','clear','scatter']
    data = {(int(r['a']),int(r['b']),r['arm'],int(r['tick']),int(r['island'])):
            [float(r[k]) for k in fields] for r in rows}
    if len(data)!=len(rows) or len(data)!=27648:
        raise ValueError('Incomplete census')
    v = np.array([[[[data[a,b,k,h,i] for i in range(48)] for a,b in pairs]
                   for k in arms] for h in (512,1024,1536,2048)])
    np.testing.assert_array_equal(v[...,5]-v[...,6]-v[...,7],v[...,8])
    np.testing.assert_array_equal(v[...,1]>0,v[...,2])
    for j in (2,3):
        np.testing.assert_array_equal(v[0,1,:,:,:7],v[0,j,:,:,:7])
    for row in read('communities.csv'):
        i = pairs.index((int(row['a']),int(row['b'])))
        x = v[-1,arms.index(row['arm']),i]
        np.testing.assert_allclose(x.mean(0),[float(row[k]) for k in fields],atol=1e-10,rtol=0)
    mixed = np.array([a!=b for a,b in pairs])
    contrasts = read('contrasts.csv')
    if len(contrasts)!=60:
        raise ValueError('Missing contrasts')
    for row in contrasts:
        panel = v[-1][:,mixed if row['panel']=='mixed' else ~mixed]
        vals = panel[...,fields.index(row['metric'])].mean(axis=1)
        x,y = vals[1],vals[arms.index(row['comparator'])]
        d = x-y
        m = d.mean()
        h = t.ppf(.975,47)*d.std(ddof=1)/np.sqrt(48)
        np.testing.assert_allclose([x.mean(),y.mean(),m,m-h,m+h],
            [float(row[k]) for k in ('keep','alternative','delta','lower','upper')],atol=1e-10,rtol=0)
    for k,x in zip(arms,v[-1]):
        print(k,'mixed survivors',int(x[mixed,:,2].sum()),'mean legacy used',x[mixed,:,9].mean())
    print('mixed pairs with higher occupancy',sum((v[-1,1,mixed,:,0]-v[-1,0,mixed,:,0]).mean(1)>0))


if __name__=='__main__':
    audit(Path('artifacts/G007'))
