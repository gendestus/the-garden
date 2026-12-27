"""Verify G006 paired estimates against census rows."""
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
    data = {(int(r['a']),int(r['b']),r['arm'],int(r['tick']),int(r['region'])):
            [int(r[k]) for k in fields] for r in rows}
    if len(data)!=len(rows) or len(data)!=13824:
        raise ValueError('Incomplete census')
    panel = np.array([[[[data[a,b,arm,h,i] for i in range(48)] for a,b in pairs]
                       for arm in ('crossing','closed')] for h in (512,1024,1536,2048)])
    np.testing.assert_array_equal(panel[0,0],panel[0,1])
    np.testing.assert_array_equal(panel[...,0],panel[...,2]+panel[...,3])
    np.testing.assert_array_equal(panel[...,5],panel[...,10]+panel[...,11])
    for r in read('communities.csv'):
        i = pairs.index((int(r['a']),int(r['b'])))
        v = panel[-1,int(r['arm']=='closed'),i]
        np.testing.assert_allclose(v.mean(0),[float(r[k]) for k in fields],atol=1e-10,rtol=0)
    mixed = np.array([a!=b for a,b in pairs])
    contrasts = read('contrasts.csv')
    if len(contrasts)!=78:
        raise ValueError('Missing contrasts')
    for row in contrasts:
        sel = mixed if row['policies']=='different' else ~mixed
        x,y = panel[int(row['tick'])//512-1][:,sel][:,:,:,fields.index(row['metric'])].mean(axis=1)
        d = x-y
        m = d.mean()
        h = t.ppf(.975,47)*d.std(ddof=1)/np.sqrt(48)
        np.testing.assert_allclose([x.mean(),y.mean(),m,m-h,m+h],
            [float(row[k]) for k in ('crossing','closed','delta','lower','upper')],atol=1e-10,rtol=0)
    opened,closed = panel[-1][:,mixed]
    gained = (opened[:,:,3]>0) & (closed[:,:,3]==0)
    lost = (closed[:,:,3]>0) & (opened[:,:,3]==0)
    print("recipient gains, losses, gains with migrant ancestry",gained.sum(),lost.sum(),
          (gained & (opened[:,:,10]>0)).sum())
    for arm,x in zip(('crossing','closed'),panel[-1]):
        v = x[mixed].reshape(-1,len(fields))
        print(arm,dict(zip(fields,v.sum(0).tolist())), 'migrant destinations',int((v[:,10]>0).sum()))


if __name__=='__main__':
    audit(Path('artifacts/G006'))
