"""Recompute the G003-K contrasts and print the tick-four counts."""
import csv
import json
from pathlib import Path

import numpy as np

from second_knock_study import estimate


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    ids = [r['island'] for r in read('events.csv') if r['start']]
    paths = {}
    for r in read('paths.csv'):
        key = r['island'],r['first'],r['arm']
        if key in paths:
            raise ValueError('Duplicate replay')
        ticks = [t for t,_ in json.loads(r['shared_tick_site'])]
        for h in (4,8,32):
            if sum(t<=h for t in ticks)!=int(r[f'by{h}']):
                raise ValueError('Incorrect harvest count')
        paths[key] = dict(r,tick4=ticks.count(4))
    if len(paths)!=12*len(ids) or len(set(ids))!=len(ids):
        raise ValueError('Unexpected encounter count')

    def series(first,arm,metric):
        if arm in ('erased_gap','intact_gap'):
            return series(arm.split('_')[0],'gap',metric)
        if arm in ('gap','gap_cut'):
            suffix = arm[3:]
            return series(first,'seven'+suffix,metric)-series(first,'three'+suffix,metric)
        return np.array([float(paths[i,first,arm][metric]) for i in ids])

    for r in read('estimates.csv'):
        a,b = [series(r['first'],r[k],r['metric']) for k in ('a','b')]
        expected = [float(r[k]) for k in ('n','mean_a','mean_b','delta','lower','upper')]
        np.testing.assert_allclose(estimate(list(zip(a,b))),expected,atol=1e-10,rtol=0)
    print('after loss: arm tick4 by8 by32')
    for arm in ('natural','three','seven','quiet'):
        print(arm,*(int(series('erased',arm,m).sum()) for m in ('tick4','by8','by32')))


if __name__=='__main__':
    audit(Path('artifacts/G003-K'))
