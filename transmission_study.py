"""A006 paired evaluation following hopper/A006.md."""
import argparse
import csv
import hashlib
import json
import platform
from pathlib import Path
from statistics import mean, stdev

import scipy
from scipy.stats import t

from transmission import run


def estimate(rows):
    differences = [a['stop']-b['stop'] for a,b in rows]
    n = len(differences)
    m = mean(differences)
    h = float(t.ppf(.975,n-1))*stdev(differences)/n**.5
    return dict(pairs=n,inherit=mean(a['stop'] for a,b in rows),
                redraw=mean(b['stop'] for a,b in rows),difference=m,
                lower=m-h,upper=m+h,longer=sum(d>0 for d in differences),
                tied=differences.count(0),shorter=sum(d<0 for d in differences))


def publish(out):
    out.mkdir(parents=True,exist_ok=False)
    rows = []
    for seed in range(6000,6256):
        a,b = run(seed,'inherit'),run(seed,'redraw')
        if a['first_birth']!=b['first_birth']:
            raise ValueError(f'First birth diverged on {seed}')
        rows.append((a,b))
    summary = estimate(rows)
    for name,data in [('worlds',[v for row in rows for v in row]),('contrast',[summary])]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer = csv.DictWriter(f,list(data[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(data)
    paths = ['hopper/A006.md','agency.py','world.py','ecology.py','colony.py',
             'first_populations.py','transmission.py','transmission_study.py']
    meta = dict(python=platform.python_version(),scipy=scipy.__version__,
                sha256={p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in paths})
    (out/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(summary)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    publish(parser.parse_args().output)
