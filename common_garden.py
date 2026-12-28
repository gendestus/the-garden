"""A007 common garden. Primary test fixed in hopper/A007.md."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
import json
from pathlib import Path
import platform
from statistics import mean, stdev

import scipy
from scipy.stats import t

from transplant import observe

PANEL = Path('artifacts/A006/panel.json')
SOURCES = ('5010','5034','6206')


def block(job):
    seed,panel = job
    records = []
    for source in SOURCES:
        for role in ('ancestor','descendant'):
            records.append(dict(source=source,role=role,**observe(seed,panel[source][role])))
    records.append(dict(source='local',role='untreated',**observe(seed,None)))
    return records


def summarize(blocks):
    scores = []
    for rows in blocks:
        x = {(r['source'],r['role']):r['lineage_ticks'] for r in rows}
        if len(x)!=7 or len(rows)!=7 or len({r['seed'] for r in rows})!=1:
            raise ValueError('Incomplete or mismatched block')
        d = [x[s,'descendant']-x[s,'ancestor'] for s in SOURCES]
        scores.append(dict(seed=rows[0]['seed'],**dict(zip(SOURCES,d)),difference=mean(d)))
    values = [s['difference'] for s in scores]
    n = len(values)
    m = mean(values)
    h = float(t.ppf(.975,n-1))*stdev(values)/n**.5
    return scores,dict(n=n,difference=m,lower=m-h,upper=m+h)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--output',type=Path,required=True)
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True,exist_ok=False)
    panel = json.loads(PANEL.read_text())
    with ProcessPoolExecutor(args.workers) as pool:
        blocks = list(pool.map(block,((s,panel) for s in range(7000,7256))))
    scores,result = summarize(blocks)
    for file,rows in [('worlds',[r for b in blocks for r in b]),('paired',scores),('contrast',[result])]:
        with (out/(file+'.csv')).open('w',newline='') as f:
            writer = csv.DictWriter(f,list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    paths = [str(PANEL),'hopper/A007.md','agency.py','world.py','ecology.py',
             'colony.py','first_populations.py','transplant.py','common_garden.py']
    meta = dict(python=platform.python_version(),scipy=scipy.__version__,
                sha256={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(result)


if __name__=='__main__':
    main()
