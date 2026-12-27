"""Verify all G003-L estimates directly from the recorded shared harvests."""
import csv
import json
from collections import Counter
from itertools import permutations
from pathlib import Path

import numpy as np
from scipy.stats import t


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    ids = [r['island'] for r in read('events.csv') if r['start']]
    paths = read('paths.csv')
    if [(r['island'],int(r['mask'])) for r in paths]!=[(i,m) for i in ids for m in range(8)]:
        raise ValueError('Incomplete or unordered paths')
    estimates = read('estimates.csv')
    for metric,h in [('tick4',4),('by4',4),('by8',8),('by32',32)]:
        counts = [sum((i==4 if metric=='tick4' else i<=h)
                      for i,_ in json.loads(r['shared_tick_site'])) for r in paths]
        np.testing.assert_array_equal(counts,[int(r[metric]) for r in paths])
        v = np.array(counts).reshape(-1,8).T
        bits = {'action':1,'broadcast':2,'memory':4}
        deltas = {'quiet_minus_seven':v[7]-v[0]}
        for name,b in bits.items():
            deltas[name+'_alone'] = v[b]-v[0]
            deltas[name+'_last'] = v[7]-v[7-b]
            changes = []
            for order in permutations(bits.values()):
                m = sum(order[:order.index(b)])
                changes.append(v[m+b]-v[m])
            deltas[name] = np.mean(changes,axis=0)
        for name,d in deltas.items():
            row, = [r for r in estimates if r['metric']==metric and r['contrast']==name]
            half = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
            np.testing.assert_allclose([float(row[k]) for k in ('n','delta','lower','upper')],
                                       [len(d),d.mean(),d.mean()-half,d.mean()+half],atol=1e-12,rtol=0)
        shifts = Counter()
        for a,b,d in zip(paths[::8],paths[7::8],v[7]-v[0]):
            shifts[a['mark'],b['mark']] += int(d)
        print(metric,'quiet',v[7].sum(),'seven',v[0].sum(),'net by broadcast pair',dict(shifts))


if __name__=='__main__':
    audit(Path('artifacts/G003-L'))
