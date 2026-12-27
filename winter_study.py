"""G002-B · The Long Winter. Factorial training and paired ecological tests."""
import argparse
import csv
import hashlib
import itertools
import json
import platform
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

from island_policy import improve, initialize
from winter import LEVELS, LAYOUTS, PRICES, N, TICKS, prediction, rollout

SEEDS = (2201,2202,2203,2204)
UPDATES, BATCH, EVAL = 192, 8, 24


def train(key, updates, cache):
    seed, sites, layout, price = key
    state, log = initialize(seed), []
    path = cache/('-'.join(map(str,key))+'.npz') if cache else None
    if path and path.exists():
        with np.load(path, allow_pickle=False) as data:
            state = {k:data[k] for k in state}
            log = data['log'].tolist()
    print('G002-B', *key, 'from update',len(log),flush=True)
    for i in range(len(log),updates):
        w, scores, _, _ = rollout(seed,BATCH,sites,layout,price,state['x'],update=i)
        means = improve(state,w,scores,i)
        log.append([i+1,means.mean()/TICKS,w.stats['meals'].sum(),
                    w.stats['emitted'].sum(),w.stats['decisions'].sum()])
        if path and ((i+1)%16 == 0 or i+1 == updates):
            tmp = path.with_suffix('.tmp.npz')
            np.savez(tmp, **state, log=np.asarray(log))
            tmp.replace(path)
    return state['x'], [[int(a), float(b), int(c), int(d), int(e)] for a,b,c,d,e in log]


def worker(job):
    key, updates, count, cache = job
    seed, sites, layout, price = key
    weights, history = train(key,updates,cache)
    cases, samples, tally = [], [], []
    for food, pattern in itertools.product(LEVELS,LAYOUTS):
        native = (sites,layout)==(food,pattern)
        for mode in (('audit','muted','shuffled','hidden','omit') if native else ('normal',)):
            w, _, audit, counter = rollout(seed,count,food,pattern,price,weights,mode,
                                          sample=selected if mode=='omit' else None)
            if mode=='audit':
                selected = audit.sample
                original = w.lifetime.copy()
                diagnostic = {k:float(v.sum()) for k,v in audit.stats.items()}
                for col, target in enumerate(('food','energy'),1):
                    for by_mark, kind in enumerate(('speaking','mark')):
                        diagnostic[f'{kind}_{target}_gain'] = prediction(audit.hist,col,by_mark)
                for i, hist in enumerate(audit.hist):
                    tally.extend([*key,i,j,*line] for j,line in enumerate(hist))
            if mode=='omit':
                for i,(t,slot,mark,action) in enumerate(selected):
                    if t<0:
                        np.testing.assert_array_equal(w.lifetime[i],original[i])
                        continue
                    if counter[i]<0:
                        raise ValueError('Missing replay event')
                    samples.append([*key,i,t,slot,mark,action,counter[i],original[i,slot],
                                    w.lifetime[i,slot],original[i].sum()-w.lifetime[i].sum()])
                continue
            label = 'normal' if mode=='audit' else mode
            for i in range(count):
                cases.append([*key,food,pattern,label,i,w.lifetime[i].sum(),(w.energy[i]>0).sum(),
                              *[v[i] for v in w.stats.values()]])
    return key, weights.tolist(), history, cases, samples, tally, diagnostic


def summarize(cases, seeds):
    grouped = {}
    for seed, trained, origin, price, sites, layout, mode, island, ticks, *_ in cases:
        grouped.setdefault((seed,trained,origin,price,sites,layout,mode),[]).append(ticks/(N*TICKS))
    results = []
    for seed,sites,layout,price in itertools.product(seeds,LEVELS,LAYOUTS,PRICES):
        def score(mode='normal', trained=sites, origin=layout):
            return float(np.mean(grouped[seed,trained,origin,price,sites,layout,mode]))
        normal = score()
        away = [score('normal',f,p) for f,p in itertools.product(LEVELS,LAYOUTS) if (f,p)!=(sites,layout)]
        results.append(dict(seed=seed,sites=sites,layout=layout,price=price,survival=normal,
                            delivery=100*(normal-score('muted')),identity=100*(normal-score('shuffled')),
                            visibility=100*(normal-score('hidden')),home=100*(normal-np.mean(away))))
    return results


def average(rows, key, **filters):
    return float(np.mean([r[key] for r in rows if all(r[k]==v for k,v in filters.items())]))


def ecology(results, seeds):
    contrasts = []
    for seed in seeds:
        rows = [r for r in results if r['seed']==seed]
        for metric in ('delivery','visibility'):
            x = [average(rows,metric,sites=n) for n in LEVELS]
            placement = average(rows,metric,layout='clustered')-average(rows,metric,layout='dispersed')
            # Spread across balanced marginal means, not the largest observed cell.
            layout_sd = abs(placement)/2
            level_sd = float(np.std(x))
            contrasts.append(dict(seed=seed,metric=metric,cluster_minus_dispersed=placement,
                                  middle_minus_extremes=x[1]-(x[0]+x[2])/2,
                                  layout_sd=layout_sd,abundance_sd=level_sd))
    return contrasts


def chart(results, out):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 555">',
           '<title>G002-B · Survival by landscape and price of speaking</title>',
           '<rect width="100%" height="100%" fill="#faf9f4"/>',
           '<g fill="#183744" font-family="sans-serif" font-size="17">',
           '<text x="40" y="52" font-size="26">The Long Winter   /   Time survived</text>',
           '<text x="40" y="90">Mean share of 512 ticks lived on fresh islands in the training environment</text>']
    for j,price in enumerate(PRICES):
        svg.append(f'<text x="{405+j*196}" y="142" text-anchor="middle">Cost {price}</text>')
    for i,(sites,layout) in enumerate(itertools.product(LEVELS,LAYOUTS)):
        y = 164+54*i+10*(i//2)
        svg.append(f'<text x="40" y="{y+29}">{sites} sites · {layout}</text>')
        for j,price in enumerate(PRICES):
            value = average(results,'survival',sites=sites,layout=layout,price=price)
            x = 312+196*j
            svg.append(f'<rect x="{x}" y="{y}" width="186" height="46" fill="#d9e9e5"/>'
                       f'<rect x="{x}" y="{y+38}" width="{186*value}" height="8" fill="#12655e"/>'
                       f'<text x="{x+93}" y="{y+26}" text-anchor="middle">{value:.2%}</text>')
    svg.append('<text x="40" y="536">Bar lengths run from zero to 100%. Each training seed receives equal weight.</text></g></svg>')
    (out/'winter.svg').write_text('\n'.join(svg),encoding='utf8')


def article(results, contrasts, samples, behavior, cases, out):
    lines = []
    for n, p in itertools.product(LEVELS, LAYOUTS):
        cells = [average(results,k,sites=n,layout=p) for k in ('delivery','identity','visibility','home')]
        lines.append(f'| {n} | {p} | '+ ' | '.join(f'{x:+.2f}' for x in cells)+' |')
    table = '\n'.join(lines)
    delivery = [r for r in contrasts if r['metric']=='delivery']
    middle = average(delivery,'middle_minus_extremes')
    larger = sum(r['layout_sd']>r['abundance_sd'] for r in delivery)
    delta = [r[10]-r[11] for r in samples]
    observation = (f"I could run that test on {len(delta):,} islands. The listener lived longer with the message "
                   f"on {sum(x>0 for x in delta):,}, a shorter time on {sum(x<0 for x in delta):,}, "
                   f"and exactly as long on {sum(x==0 for x in delta):,}.") if delta else 'No usable deliveries occurred.'
    encounters = []
    for layout in LAYOUTS:
        group = [d for d in behavior if d['trained_layout']==layout]
        total = lambda k: sum(d[k] for d in group)
        decisions = sum(c[10] for c in cases if c[1:3]==c[4:6] and c[6]=='normal' and c[2]==layout)
        if total('visible') and decisions:
            approach = (total('approached')-total('hidden_approach'))/total('visible')
            withdraw = (total('withdrew')-total('hidden_withdraw'))/total('visible')
            encounters.append(f"| {layout} | {total('visible')/decisions:.1%} | "
                              f"{1000*total('returns')/decisions:.1f} | {100*approach:+.2f} | {100*withdraw:+.2f} |")
    movement = '\n'.join(encounters)
    heard = sum(d['hearing'] for d in behavior)
    changed = sum(d['changed_action'] for d in behavior)
    note = f"""# The Garden · Field Note 11
## The long winter

Imagine an island with twelve places to eat. Now take those same twelve meals and put them in three small groves. The walk to breakfast changes. So does the chance of meeting somebody there.

I ran that comparison with six, twelve and thirty-six food sites. In each landscape, I made speaking free, charged a quarter of a turn's energy, or charged a whole turn. The inhabitants started in the same locations in every version.

![Survival across food conditions and communication prices](winter.svg)

### Did the listeners benefit?

I replayed each population's evaluation with its weights frozen. Each entry below is a difference in percentage points of possible survival time, averaged equally over all three prices and the training seeds.

| Sites | Placement | Hearing | Mark identity | Seeing neighbors | Home advantage |
|---|---|---:|---:|---:|---:|
{table}

Hearing compares normal delivery with muting. Mark identity compares normal delivery with shuffled marks. Seeing neighbors compares visible bodies with hidden ones, leaving collisions in place. Home advantage compares the locally trained policy with five others trained elsewhere at the same price and tested here.

The hearing benefit at twelve sites differed from the average of the two extremes by {middle:+.2f} points. Placement produced more variation in that benefit than abundance in {larger} of {len(delivery)} training seeds. These are small exploratory comparisons. Check the paired results before drawing conclusions from the averages.

### Passing the same neighbor twice

I counted a return when an inhabitant saw the same neighbor again after at least one turn out of sight. For each decision with a visible neighbor I also asked which way the inhabitant would have tried to move if I had hidden the other bodies for just that moment.

| Placement | Decisions with company | Returns per 1,000 decisions | Change in approaches | Change in withdrawals |
|---|---:|---:|---:|---:|
{movement}

The last two columns are percentage points relative to hiding bodies. These are pooled choices before collision resolution. A longer life contributes more observations.

### Erasing one message

Of {int(heard):,} decisions with a message, {int(changed):,} would have selected a different physical action if the inbox had been empty that turn. A different choice could still lead to the same outcome.

I picked one delivered message at random on each eligible home island and replayed its history without that one delivery. The sender still paid. {observation}

A missed meal can change where an inhabitant walks next and who reaches another patch first. This comparison includes those downstream consequences. It cannot tell us what the sender intended.

[Design](../../Winter.md) · [Paired effects](effects.csv) · [Behavior](behavior.csv) · [Message replays](messages.csv). Draft prepared with ChatGPT.
"""
    (out/'field-note-11.md').write_text(note,encoding='utf8')


def write_csv(out, name, columns, rows):
    with (out/(name+'.csv')).open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(columns.split())
        writer.writerows(rows)


def generate(out, workers, cache=None, seeds=SEEDS, updates=UPDATES, count=EVAL):
    files = ('winter','winter_study','island','island_policy','signaling')
    meta = dict(study='G002-B v1', seeds=seeds, updates=updates, evaluation=count, batch=BATCH,
                python=platform.python_version(), numpy=np.__version__, rng='PCG64',
                hashes={m:hashlib.sha256(Path(__file__).with_name(m+'.py').read_bytes()).hexdigest()
                        for m in files})
    if cache:
        cache = cache/hashlib.sha256(json.dumps(meta,sort_keys=True).encode()).hexdigest()
        cache.mkdir(parents=True,exist_ok=True)
    keys = list(itertools.product(seeds, LEVELS, LAYOUTS, PRICES))
    cases, training, messages, tally, behavior, policies = [], [], [], [], [], {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        jobs = ((key,updates,count,cache) for key in keys)
        for key, weights, log, records, samples, hist, diagnostic in pool.map(worker,jobs):
            policies['-'.join(map(str,key))] = weights
            training.extend([*key,*line] for line in log)
            cases.extend(records)
            messages.extend(samples)
            tally.extend(hist)
            behavior.append([*key,*diagnostic.values()])
    prefix = 'seed trained_sites trained_layout price '
    write_csv(out,'islands',prefix+'test_sites test_layout mode island live_ticks survivors decisions '
              'meals emitted cost delivered altered contests adjacent',cases)
    write_csv(out,'training',prefix+'update live_fraction meals emitted decisions',training)
    write_csv(out,'messages',prefix+'island tick receiver mark original_action omitted_action '
              'original_lifetime omitted_lifetime island_gain_ticks',messages)
    write_csv(out,'signals',prefix+'island mark decisions food_visible energy_sum',tally)
    behavior_header = prefix+' '.join(diagnostic)
    write_csv(out,'behavior',behavior_header,behavior)
    records = [dict(zip(behavior_header.split(),row)) for row in behavior]
    results = summarize(cases,seeds)
    write_csv(out,'effects',' '.join(results[0]),[r.values() for r in results])
    contrasts = ecology(results,seeds)
    meta['contrasts'] = contrasts
    (out/'summary.json').write_text(json.dumps(meta,indent=2,allow_nan=False)+'\n')
    (out/'policies.json').write_text(json.dumps(policies,allow_nan=False)+'\n')
    chart(results,out)
    article(results,contrasts,messages,records,cases,out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=Path('runs/G002-B'))
    parser.add_argument('--workers',type=int,default=4)
    args = parser.parse_args()
    if args.output.exists() or args.workers < 1:
        parser.error('Use a fresh destination and positive worker count')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.output.parent) as tmp:
        out = Path(tmp)/'study'
        out.mkdir()
        generate(out,args.workers,Path('runs/winter-cache'))
        out.rename(args.output)
