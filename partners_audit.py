"""Independently check G003-O contrasts from site winner records."""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import t


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    pairs = {r['island']:(int(r['sender']),int(r['receiver']))
             for r in read('events.csv') if r['start']}
    paths = {}
    for r in read('paths.csv'):
        key = r['island'],r['heard']
        if key in paths:
            raise ValueError('Duplicate replay')
        paths[key] = json.loads(r['tick_site_winners'])
    if len(paths)!=3*len(pairs):
        raise ValueError('Incomplete replays')
    estimates = read('estimates.csv')
    if len(estimates)!=105:
        raise ValueError('Unexpected estimate count')
    for h in (2,4,8,16,32):
        stats = {}
        for w in '730':
            rows = []
            for i,(s,r) in pairs.items():
                groups = [set(ids) for tick,_,ids in paths[i,w] if tick<=h]
                a,b = [sum(slot in g for g in groups) for slot in (s,r)]
                both = sum({s,r}<=g for g in groups)
                solo = sum(len(g)==1 and bool(g & {s,r}) for g in groups)
                rows.append(dict(shared=both,sender=a,listener=b,pair_meals=a+b,solo=solo,
                                 other_partner=a+b-2*both-solo,island_meals=sum(map(len,groups))))
            stats[w] = {k:np.array([z[k] for z in rows]) for k in rows[0]}
            if h==32:
                print(w,{k:int(v.sum()) for k,v in stats[w].items()})
        for row in estimates:
            if int(row['through'])!=h:
                continue
            x,y = [stats[row[k]][row['metric']] for k in ('a','b')]
            d = x-y
            half = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
            np.testing.assert_allclose([len(d),x.mean(),y.mean(),d.mean(),d.mean()-half,d.mean()+half],
                [float(row[k]) for k in ('n','mean_a','mean_b','delta','lower','upper')],atol=1e-12,rtol=0)


if __name__=='__main__':
    audit(Path('artifacts/G003-O'))
