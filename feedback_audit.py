"""Recompute G003-J estimates and count listener-sourced inbox switches."""
import csv
from pathlib import Path

import numpy as np

from return_signal_study import GROUPS, METRICS, decompose, estimate


def audit(folder):
    def read(name):
        with (folder/name).open(newline='',encoding='utf8') as f:
            return list(csv.DictReader(f))

    records = read('probes.csv')
    published = read('estimates.csv')
    print('population eligible inbox_3_to_7 both_from_listener inbox_contribution_sum')
    for seed in GROUPS:
        rows = [r for r in records if int(r['population'])==seed]
        keys = {r['island'] for r in read('events.csv') if int(r['population'])==seed and r['start']}
        if len(keys)!=len(rows) or keys!={r['island'] for r in rows}:
            raise ValueError('Encounter mismatch')
        for r in rows:
            a,b = [{k:float(r[arm+'_'+k]) for k in ('send','open')} for arm in ('intact','erased')]
            for k,v in decompose(a,b,float(r['ab']),float(r['ba'])).items():
                np.testing.assert_allclose(float(r[k]),v,atol=1e-12)
        for k in METRICS:
            entry, = [p for p in published if int(p['population'])==seed and p['metric']==k]
            part = k.endswith('_part')
            vals = [(float(r[k]),0.) if part else
                    (float(r['erased_'+k]),float(r['intact_'+k])) for r in rows]
            labels = ['n','erased','intact','delta','lower','upper']
            for label,value in zip(labels,estimate(vals)):
                if entry[label]:
                    np.testing.assert_allclose(float(entry[label]),value,atol=1e-10,rtol=0)
        switches = [r for r in rows if r['intact_inbox']=='3' and r['erased_inbox']=='7']
        direct = [r for r in switches if r['intact_reply']==r['erased_reply']=='1']
        print(seed,len(rows),len(switches),len(direct),sum(float(r['inbox_part']) for r in direct))


if __name__=='__main__':
    audit(Path('artifacts/G003-J'))
