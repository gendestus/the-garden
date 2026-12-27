"""G003-F. Paired cumulative differences over time since a single delivery."""
import argparse
import csv
import hashlib
import json
import platform
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import scipy
from scipy.stats import t

from island_policy import PARAMETERS
from restless import FIELDS, HORIZONS, MIXED, N, Orchard, TARGET, labels
from silence_study import SOURCE

COUNT, SPLIT, BLOCK = 512, 131, 16
GROUPS = (*TARGET,MIXED)
EVENT = ['start','decision','sender','receiver','sender_population','receiver_population',
         'raw','target','prior_failure','sender_energy','receiver_energy','alive']
DISTRIBUTION = ['others_live_up','others_live_down','others_meals_up','others_meals_down']


def run(job):
    seed,begin,policies,cache = job
    path = cache/f'{seed}-{begin}.json'
    if path.exists():
        return json.loads(path.read_text())
    print('G003-F',seed,begin,flush=True)
    records = []
    for i in range(begin,min(begin+BLOCK,COUNT)):
        world = Orchard(seed,i,SPLIT,policies)
        event = world.find()
        if event is None:
            records.append([seed,i,[world.start]+[None]*(len(EVENT)-1),{}])
            continue
        records.append([seed,i,event,{a:world.branch(a) for a in labels(seed)}])
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(records,allow_nan=False))
    tmp.replace(path)
    return records


def differences(seed,event,branches):
    sender,receiver = event[2:4]
    other = (np.arange(N)!=sender)&(np.arange(N)!=receiver)
    main,ledger = branches['target']
    for control in labels(seed)[1:]:
        rows,slots = branches[control]
        for j,h in enumerate(HORIZONS):
            if main[j][:2]!=['target',h] or rows[j][:2]!=[control,h]:
                raise ValueError('Mismatched horizon')
            delta = np.subtract(main[j][2:],rows[j][2:])
            gains = (np.subtract(ledger[j],slots[j]))[other]
            counts = [int((sign*gains[:,k]>0).sum()) for k in range(2) for sign in (1,-1)]
            yield control,h,np.r_[delta,counts]


def summarize(records):
    groups = {}
    for seed,index,event,branches in records:
        if not branches:
            continue
        for control,h,delta in differences(seed,event,branches):
            for subset in ('all','prior_failure' if event[8] else 'other'):
                groups.setdefault((seed,subset,control,h),[]).append(delta)
    rows = []
    for key,values in sorted(groups.items()):
        n = len(values)
        means = np.mean(values,axis=0)
        widths = (t.ppf(.975,n-1)*np.std(values,axis=0,ddof=1)/np.sqrt(n)
                  if n>1 else np.zeros_like(means))
        for name,m,w in zip(FIELDS+DISTRIBUTION,means,widths):
            rows.append([*key,name,n,m,m-w if w else None,m+w if w else None])
    return rows


def chart(out,lookup):
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 980 760">',
             '<rect width="980" height="760" fill="#faf7ed"/>',
             '<g font-family="sans-serif" font-size="15" fill="#143d37">',
             '<text x="35" y="42" font-size="26">After one delivery</text>',
             '<text x="35" y="73">Mean cumulative difference and 95% island intervals. Each row has its own scale.</text>']
    for j,title in enumerate(('3405 vs silence','3403 vs silence','Mixed vs raw')):
        parts.append(f'<text x="{220+300*j}" y="110" text-anchor="middle" font-weight="bold">{title}</text>')
    for row,(metric,title) in enumerate([('receiver_repeats','Listener repeat failures'),
                                         ('population_meals','Meals across the island'),
                                         ('population_live','Live ticks across the island')]):
        top = 155+row*195
        parts.append(f'<text x="35" y="{top-17}">{title}</text>')
        series = [[lookup.get((s,'all',labels(s)[1],h,metric)) for h in HORIZONS] for s in GROUPS]
        extent = max([.01]+[abs(v) for line in series for point in line if point
                             for v in point[1:] if v is not None])
        for j,line in enumerate(series):
            left = 100+300*j
            for factor in (-1,0,1):
                y = top+60+factor*60
                color = '#829990' if factor==0 else '#d7ded5'
                parts.append(f'<path d="M{left} {y}h240" stroke="{color}"/>')
                if j==0:
                    parts.append(f'<text x="88" y="{y+5}" text-anchor="end">{-factor*extent:.2f}</text>')
            for k,point in enumerate(line):
                x = left+10+k*44
                parts.append(f'<text x="{x}" y="{top+144}" text-anchor="middle">{HORIZONS[k]}</text>')
                if point:
                    _,mu,lo,hi = point
                    mid = top+60
                    scale = 60/extent
                    if lo is not None:
                        parts.append(f'<path d="M{x} {mid-lo*scale}V{mid-hi*scale}" stroke="#649c93" stroke-width="3"/>')
                    parts.append(f'<circle cx="{x}" cy="{mid-mu*scale}" r="4" fill="#184d43"/>')
    parts.append('<text x="35" y="735">Ticks since delivery, equally spaced observation points. Dots without bars have no interval estimate.</text>')
    (out/'trajectories.svg').write_text('\n'.join(parts+['</g></svg>']))


def report(out,records,estimates):
    lookup = {tuple(r[:5]):r[5:] for r in estimates}
    chart(out,lookup)
    trajectories,roles,early = [],[],[]
    for seed in GROUPS:
        control = labels(seed)[1]
        title = str(seed) if seed!=MIXED else 'Mixed'
        n = sum(bool(b) for s,_,_,b in records if s==seed)

        def fmt(h,metric,subset='all',interval=False):
            row = lookup.get((seed,subset,control,h,metric))
            if not row:
                return 'NA'
            count,mu,low,high = row
            value = f'{mu:+.3f}'
            if interval:
                value += f' [{low:+.3f}, {high:+.3f}]' if low is not None else ' [NA]'
            return value

        for h in HORIZONS:
            cells = [title,str(h)]+[fmt(h,m) for m in ('receiver_repeats','excess',
                     'receiver_new_cells','population_discoveries','population_meals','population_live')]
            trajectories.append('| '+' | '.join(cells)+' |')
        vals = [fmt(128,role+'_live',interval=True) for role in ('sender','receiver','others','population')]
        roles.append('| '+' | '.join([title,str(n),*vals])+' |')
        k = sum(bool(b) and bool(e[8]) for s,_,e,b in records if s==seed)
        early.append(f'| {title} | {k} | '+fmt(4,'receiver_repeats','prior_failure',True)+' | '+
                     fmt(128,'population_meals',interval=True)+' |')
    note = f"""# The Garden · Field Note 20

## The Restless Orchard

One inhabitant tries to harvest a tree. Too few neighbors join in.
A message arrives. Could interrupting the next attempt help someone
else eat later? We replayed the same instant with one delivery changed
and followed all sixteen inhabitants for another 128 decisions.

In 3405 and 3403 the comparison is the original mark minus silence.
On mixed islands it is one translated delivery minus that same delivery
left untranslated. Every other message follows the ordinary rules.

![Paired trajectories over 128 ticks](trajectories.svg)

### Did the interruption help?

The first outcome uses only listeners who had just failed. Fewer repeat
failures give a negative difference. The meal comparison includes all
selected encounters. Brackets show exploratory 95% paired island intervals.

| Population | Prior failures | Repeat failures by tick 4 | Island meals by tick 128 |
|---|---:|---:|---:|
{chr(10).join(early)}

### Who gained time?

Each entry counts additional live ticks accumulated through tick 128.
Others is the sum across fourteen slots. A small total can hide gains
and losses in different individuals. See [paired outcomes](differences.csv)
for how many bystanders gained or lost time and meals.

| Population | Islands | Sender | Listener | Others | Total |
|---|---:|---:|---:|---:|---:|
{chr(10).join(roles)}

### How the two futures diverged

These are cumulative differences. Repeats and fresh cells belong to the
listener. Excess occupancy, first sightings of ripe sites by individuals,
meals and live ticks are island totals.

| Population | Tick | Repeats | Excess | Fresh cells | Sightings | Meals | Live ticks |
|---|---:|---:|---:|---:|---:|---:|---:|
{chr(10).join(trajectories)}

Different directions across horizons can suggest a mechanism but cannot
establish mediation. The comparison concerns one message among surviving
partners. Translating every message for a whole episode is a different
intervention. See the [protocol](../../Restless.md) and [estimates](estimates.csv).
"""
    (out/'field-note-20.md').write_text(note,encoding='utf8')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    raw = Path('artifacts/G003-B/policies.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=SOURCE:
        raise ValueError('Expected published G003-B policies')
    policies = json.loads(raw)
    weights = {s:np.asarray(policies[f'{s}-joint']['2048']) for s in TARGET}
    if any(x.shape!=(PARAMETERS,) or not np.isfinite(x).all() for x in weights.values()):
        raise ValueError('Invalid policy')
    files = 'island island_policy signaling commons silence silence_study first_word restless restless_study'
    meta = json.dumps(dict(source=SOURCE,count=COUNT,split=SPLIT,groups=GROUPS,horizons=HORIZONS,
                           python=platform.python_version(),numpy=np.__version__,scipy=scipy.__version__,
                           code={p:hashlib.sha256(Path(p+'.py').read_bytes()).hexdigest()
                                 for p in files.split()}),sort_keys=True,indent=2)
    cache = Path('runs/G003-F')/hashlib.sha256(meta.encode()).hexdigest()
    cache.mkdir(parents=True,exist_ok=True)
    jobs = [(s,i,weights,cache) for s in GROUPS for i in range(0,COUNT,BLOCK)]
    records = []
    with ProcessPoolExecutor(args.workers) as pool:
        for batch in pool.map(run,jobs):
            records.extend(batch)
    if [(s,i) for s,i,_,_ in records]!=[(s,i) for s in GROUPS for i in range(COUNT)]:
        raise ValueError('Incomplete islands')
    out = args.output
    out.mkdir(parents=True)
    (out/'manifest.json').write_text(meta)
    estimates = summarize(records)
    base = ['population','island']
    for name,header,rows in [
        ('events',base+EVENT,([s,i,*event] for s,i,event,_ in records)),
        ('branches',base+['arm','horizon',*FIELDS],
         ([s,i,*row] for s,i,_,b in records for rows,_ in b.values() for row in rows)),
        ('differences',base+['control','horizon',*FIELDS,*DISTRIBUTION],
         ([s,i,a,h,*d] for s,i,e,b in records if b for a,h,d in differences(s,e,b))),
        ('estimates',['population','subset','control','horizon','metric','n','mean','low','high'],estimates)]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)
            writer.writerows(rows)
    report(out,records,estimates)


if __name__=='__main__':
    main()
