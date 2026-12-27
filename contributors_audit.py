"""Recompute the G008 lineage gaps and energy accounting from each census."""
import csv
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import t


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    rows = read('census.csv')
    fields = list(rows[0])[6:]
    final,seen = {},set()
    for r in rows:
        seed,mode,fee,flip,tick,i = (int(r['seed']),r['mode'],int(r['cost']),
                                     int(r['flip']),int(r['tick']),int(r['island']))
        key = seed,mode,fee,flip,i
        if (key,tick) in seen or tick not in (512,1024,1536,2048):
            raise ValueError('Unexpected census')
        seen.add((key,tick))
        v = [float(r[k]) for k in fields]
        a,b,n,p,_,events,cost,stored,used,balance,own,other,_ = v
        if (a+b,cost,stored-used,own+other,n>0)!=(n,events*fee,balance,used,p):
            raise ValueError('Invalid accounting')
        if tick==2048:
            final[key] = v
    if len(seen)!=24576 or len(final)!=6144:
        raise ValueError('Incomplete census')
    populations = read('populations.csv')
    contrasts = read('contrasts.csv')
    if len(populations)!=40 or len(contrasts)!=3:
        raise ValueError('Missing estimates')
    gaps = {c:[] for c in (0,2,8)}
    counts = {c:Counter() for c in gaps}
    for r in populations:
        s,m,c = int(r['seed']),r['mode'],int(r['cost'])
        values = np.array([[final[s,m,c,f,i] for i in range(96)]
                           for f in range(2 if m=='half' else 1)])
        np.testing.assert_allclose(values.mean((0,1)),[float(r[k]) for k in fields],atol=1e-10,rtol=0)
        if m=='half':
            gaps[c].append(values.mean(0)[:,:2])
            counts[c].update((a>0,b>0) for a,b in values[:,:,:2].reshape(-1,2))
    for r in contrasts:
        c = int(r['cost'])
        x,y = np.mean(gaps[c],axis=0).T
        d = x-y
        h = t.ppf(.975,95)*d.std(ddof=1)/np.sqrt(96)
        np.testing.assert_allclose([x.mean(),y.mean(),d.mean(),d.mean()-h,d.mean()+h],
                                   list(map(float,list(r.values())[1:])),atol=1e-10,rtol=0)
        print(c,counts[c], 'positive controller gaps',sum(v[:,0].mean()>v[:,1].mean() for v in gaps[c]))


if __name__=='__main__':
    audit(Path('artifacts/G008'))
