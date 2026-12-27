"""Reconstruct G003-M paired estimates and tick-four action transitions."""
import csv
import json
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import t


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    events = [r for r in read('events.csv') if r['start']]
    ids = [r['island'] for r in events]
    paths = {}
    for r in read('paths.csv'):
        key = r['island'],r['arm']
        if key in paths:
            raise ValueError('Duplicate replay')
        ticks = [i for i,_ in json.loads(r['shared_tick_site'])]
        act = int(r['action3'])
        row = dict(tick4=int(4 in ticks),move3=int(1<=act<=4),eat3=int(act==5),act=act)
        for h in (4,8,32):
            row[f'by{h}'] = sum(i<=h for i in ticks)
        for k,v in row.items():
            if k!='act' and int(r[k])!=v:
                raise ValueError('Invalid path score')
        paths[key] = row
    if len(paths)!=5*len(ids) or len(set(ids))!=len(ids):
        raise ValueError('Incomplete replay set')
    for r in read('estimates.csv'):
        x,y = [np.array([paths[i,r[k]][r['metric']] for i in ids]) for k in ('a','b')]
        d = x-y
        h = t.ppf(.975,len(d)-1)*d.std(ddof=1)/np.sqrt(len(d))
        np.testing.assert_allclose([len(d),x.mean(),y.mean(),d.mean(),d.mean()-h,d.mean()+h],
            [float(r[k]) for k in ('n','mean_a','mean_b','delta','lower','upper')],atol=1e-12,rtol=0)
    print('exposed',sum(int(e['receiver']) in json.loads(e['recipients']) for e in events))
    for arm in ('unchanged','listener','others','everyone','mute'):
        print(arm,*(sum(paths[i,arm][k] for i in ids) for k in ('tick4','by8','by32')))
    changes = Counter()
    for i in ids:
        a,b = paths[i,'unchanged'],paths[i,'listener']
        if a['tick4']!=b['tick4']:
            changes[b['tick4']-a['tick4'],a['act'],b['act']] += 1
    print('tick-four change, old action, new action',changes)


if __name__=='__main__':
    audit(Path('artifacts/G003-M'))
