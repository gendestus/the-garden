"""Verify the G003-I estimates and count repeat deliveries by decision."""
import csv
import json
from pathlib import Path

import numpy as np

from second_knock_study import ARMS, GROUPS, estimate, lead_site, outcomes


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    paths = {}
    for r in read('paths.csv'):
        arms = paths.setdefault((r['population'],r['island']),{})
        if r['arm'] in arms:
            raise ValueError('Duplicate replay')
        arms[r['arm']] = dict(meals=json.loads(r['shared_tick_site']),
                              contacts=json.loads(r['matching_tick_source_erased']))
    print('population arm decision2 decision3 through32')
    for seed in GROUPS:
        data = []
        counts = {k:np.zeros(33,int) for k in ('natural','silent')}
        for e in read('events.csv'):
            if int(e['population'])!=seed or not e['start']:
                continue
            v = paths.pop((str(seed),e['island']))
            site = lead_site(v)
            if set(v)!=set(ARMS) or str(site if site is not None else '')!=e['lead_site']:
                raise ValueError('Invalid replay or lead site')
            data.append({k:outcomes(p,site) for k,p in v.items()})
            for k,c in counts.items():
                for tick,source,cut in v[k]['contacts']:
                    if source==int(e['sender']) and not cut:
                        c[tick] += 1
        for r in read('estimates.csv'):
            if int(r['population'])!=seed:
                continue
            k = r['metric']
            actual = estimate([(d[r['arm']][k],d[r['comparison']][k]) for d in data if k in d[r['arm']]])
            np.testing.assert_allclose(actual,[float(r[f]) for f in
                ['n','mean_a','mean_b','delta','lower','upper']],rtol=0,atol=1e-10)
        for arm,c in counts.items():
            print(seed,arm,c[2],c[3],c.sum())
    if paths:
        raise ValueError('Unmatched replay')


if __name__=='__main__':
    audit(Path('artifacts/G003-I'))
