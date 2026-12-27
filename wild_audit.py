"""Recalculate G003-N outcomes and intervals from recorded actions and sites."""
import csv
import json
from pathlib import Path

import numpy as np
from scipy.stats import t


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    ids = {c:[] for c in '376'}
    for e in read('events.csv'):
        if e['start']:
            ids[e['cohort']].append(e['island'])
    paths = {}
    for r in read('paths.csv'):
        key = r['cohort'],r['island'],r['heard']
        if key in paths:
            raise ValueError('Duplicate replay')
        ticks = [i for i,_ in json.loads(r['shared_tick_site'])]
        a = int(r['action'])
        scores = dict(tick2=int(2 in ticks),move=int(1<=a<=4),east=int(a==4),
                      west=int(a==3),eat=int(a==5))
        for h in (4,8,32):
            scores[f'by{h}'] = sum(i<=h for i in ticks)
        if any(int(r[k])!=v for k,v in scores.items()):
            raise ValueError('Invalid score')
        paths[key] = scores
    if len(paths)!=4*sum(map(len,ids.values())):
        raise ValueError('Unexpected path count')
    estimates = read('estimates.csv')
    if len({(r['cohort'],r['a'],r['b'],r['metric']) for r in estimates})!=144:
        raise ValueError('Missing comparisons')
    for r in estimates:
        c = r['cohort']
        x,y = [np.array([paths[c,i,r[k]][r['metric']] for i in ids[c]]) for k in ('a','b')]
        d = x-y
        h = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
        np.testing.assert_allclose([len(d),x.mean(),y.mean(),d.mean(),d.mean()-h,d.mean()+h],
            [float(r[k]) for k in ('n','mean_a','mean_b','delta','lower','upper')],atol=1e-12,rtol=0)
    print('original eligible heard tick2 by8 by32')
    for c in ids:
        for w in '3760':
            print(c,len(ids[c]),w,*(sum(paths[c,i,w][k] for i in ids[c])
                                   for k in ('tick2','by8','by32')))


if __name__=='__main__':
    audit(Path('artifacts/G003-N'))
