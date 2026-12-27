"""Reconstruct sampled G003-H pairs and check published weighted contrasts."""
import csv
import json
from pathlib import Path

import numpy as np

from second_knock_study import lead_site, outcomes
from which_way_study import ACTIONS, GROUPS, OUTCOMES, scores


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    paths = {}
    for r in read('paths.csv'):
        branch = paths.setdefault((r['population'],r['island']),{})
        if r['action'] in branch:
            raise ValueError('Duplicate path')
        branch[r['action']] = r
    events = read('events.csv')
    for seed in GROUPS:
        data,leads,caught = [],0,0
        for e in events:
            if int(e['population'])!=seed or not e['start']:
                continue
            branch = paths.pop((str(seed),e['island']))
            meals = {a:json.loads(r['shared_tick_site']) for a,r in branch.items()}
            silent = dict(meals=meals['sample_control'])
            site = lead_site(dict(natural=dict(meals=meals[e['target_action']]),silent=silent))
            if site is not None:
                leads += 1
                caught += outcomes(silent,site)['catchup']
            row = {k:[float(branch[a][k]) for a in ACTIONS] for k in ('p','q')}
            data.append(scores(dict(**row,paths=[meals[a] for a in ACTIONS],
                                    first=ACTIONS.index(e['target_action']),
                                    baseline=(None,silent['meals']))))
        for r in read('estimates.csv'):
            if int(r['population'])!=seed:
                continue
            j = OUTCOMES.index(r['metric'])
            delta = np.mean([d[r['arm']][j]-d[r['comparison']][j] for d in data])
            if len(data)!=int(r['n']) or abs(delta-float(r['delta']))>1e-10:
                raise ValueError('Estimate mismatch')
        print(seed,len(data),leads,caught)
    if paths:
        raise ValueError('Unmatched paths')


if __name__=='__main__':
    print('population eligible tick2_leads same_site_catchups')
    audit(Path('artifacts/G003-H'))
