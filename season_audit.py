"""Recompute the published G004 contrasts from the island records."""
import csv
from itertools import combinations_with_replacement
from pathlib import Path

import numpy as np
from scipy.stats import t


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    rows = read('islands.csv')
    fields = list(rows[0])[5:]
    pairs = list(combinations_with_replacement(range(3401,3409),2))
    values = {}
    for r in rows:
        key = int(r['a']),int(r['b']),int(r['lean']),r['channel'],int(r['island'])
        if key in values:
            raise ValueError('Duplicate island')
        values[key] = np.array([float(r[k]) for k in fields])
    if len(values)!=13824 or len(fields)!=12:
        raise ValueError('Invalid design')
    def panel(d,k):
        return np.array([[values[a,b,d,k,i] for i in range(64)] for a,b in pairs])
    normal,lean = [panel(d,'free') for d in range(2)]
    pure = np.array([a==b for a,b in pairs])
    contrasts = dict(normal_voice=normal-panel(0,'free_cut'),
                     lean_voice=lean-panel(1,'free_cut'),
                     lean_vs_shuffle=lean-panel(1,'free_shuffle'))
    contrasts['buffer'] = contrasts['lean_voice']-contrasts['normal_voice']
    for block in (normal,lean):
        print('life, single and mixed',block[pure,:,0].mean(),block[~pure,:,0].mean())
        print('end survivors',block[pure,:,-1].mean(),block[~pure,:,-1].mean())
    communities = read('communities.csv')
    summary = read('summary.csv')
    if len(communities)!=144 or len(summary)!=48:
        raise ValueError('Incomplete tables')
    for r in communities:
        i = pairs.index((int(r['a']),int(r['b'])))
        np.testing.assert_allclose(contrasts[r['contrast']][i].mean(0),
                                   [float(r[k]) for k in fields],rtol=0,atol=1e-10)
    for r in summary:
        x = contrasts[r['contrast']][:,:,fields.index(r['metric'])].mean(1)
        m = x[pure].mean()
        h = t.ppf(.975,7)*x[pure].std(ddof=1)/np.sqrt(8)
        np.testing.assert_allclose([m,m-h,m+h,x[~pure].mean()],
            [float(r[k]) for k in ('single_mean','lower','upper','mixed_mean')],rtol=0,atol=1e-10)


if __name__=='__main__':
    audit(Path('artifacts/G004'))
