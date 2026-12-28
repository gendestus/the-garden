"""Recompute A007 from family lifetimes instead of accumulating live counts."""
import csv
import json
from functools import partial
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from scipy.stats import ttest_1samp

from first_populations import founders


def verify(seed, panel):
    results = []
    for source,role in [(s,r) for s in ('5010','5034','6206')
                        for r in ('ancestor','descendant')]+[('local','untreated')]:
        c = founders(seed)
        if source!='local':
            c.genes['p1'] = panel[source][role]
        w = c.eco.world
        for _ in range(256):
            if all(p['died'] is not None for p in w.people.values()):
                break
            c.step()
        family = []
        for i,p in w.people.items():
            while w.people[i]['parents']:
                i = w.people[i]['parents'][0]
            if i=='p1':
                family.append(p)
        ticks = sum((p['died'] or w.tick)-p['born'] for p in family)
        results.append([source,role,seed,w.tick,sum(p['died'] is None for p in w.people.values()),
                        ticks,len(family)-1,sum(p['died'] is None for p in family)])
    return results


if __name__=='__main__':
    folder = Path('artifacts/A007')
    panel = json.loads(Path('artifacts/A006/panel.json').read_text())
    with ProcessPoolExecutor(6) as pool:
        data = list(pool.map(partial(verify,panel=panel),range(7000,7256)))
    with (folder/'worlds.csv').open() as f:
        rows = list(csv.reader(f))[1:]
    if rows!=[list(map(str,r)) for group in data for r in group]:
        raise ValueError('World replay mismatch')
    scores = [[b[i+1][5]-b[i][5] for i in (0,2,4)] for b in data]
    with (folder/'paired.csv').open() as f:
        paired = list(csv.reader(f))[1:]
    if paired!=[list(map(str,[seed,*d,sum(d)//3 if sum(d)%3==0 else sum(d)/3]))
                for seed,d in enumerate(scores,7000)]:
        raise ValueError('Pairing mismatch')
    x = [sum(d)/3 for d in scores]
    ci = ttest_1samp(x,0).confidence_interval()
    with (folder/'contrast.csv').open() as f:
        result, = list(csv.reader(f))[1:]
    if any(abs(a-float(b))>1e-9 for a,b in zip([len(x),sum(x)/len(x),*ci],result)):
        raise ValueError('Interval mismatch')
    print(len(rows),'histories matched',ci)
