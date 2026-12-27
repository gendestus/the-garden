"""Rebuild G005 community statistics and map-level contrasts from the censuses."""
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
    data = {(int(r['a']),int(r['b']),r['channel'],int(r['tick']),int(r['island'])):
            [float(r[k]) for k in fields] for r in rows}
    if len(data)!=len(rows) or len(data)!=18432:
        raise ValueError('Incomplete census')
    communities = read('communities.csv')
    if len(communities)!=72:
        raise ValueError('Missing community')
    diffs = []
    pure = np.array([a==b for a,b in pairs])
    for arm in ('free','free_cut'):
        for tick in (512,1024,1536,2048):
            x = np.array([[data[a,b,arm,tick,i] for i in range(64)] for a,b in pairs])
            np.testing.assert_array_equal(x[:,:,1],x[:,:,4]+x[:,:,5])
            live = x[:,:,1]>0
            both = (x[:,:,4]>0)&(x[:,:,5]>0)
            print(arm,tick,'single live, mixed live, mixed both',live[pure].sum(),
                  live[~pure].sum(),both[~pure].sum())
        for j,(a,b) in enumerate(pairs):
            row, = [r for r in communities if (int(r['a']),int(r['b']),r['channel'])==(a,b,arm)]
            np.testing.assert_allclose(x[j].mean(0),[float(row[k]) for k in fields],atol=1e-10,rtol=0)
            assert live[j].mean()==float(row['persist'])
            if a!=b:
                assert both[j].mean()==float(row['both_policies'])
        # Complete balanced panel gives each founder equal weight.
        diffs.append(x[~pure,:,0].mean(0)-x[pure,:,0].mean(0))
    for row,d in zip(read('contrasts.csv'),[*diffs,diffs[0]-diffs[1]],strict=True):
        h = t.ppf(.975,63)*d.std(ddof=1)/8
        np.testing.assert_allclose([d.mean(),d.mean()-h,d.mean()+h],
            [float(row[k]) for k in ('mixed_minus_single','lower','upper')],atol=1e-10,rtol=0)


if __name__=='__main__':
    audit(Path('artifacts/G005'))
