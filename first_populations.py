"""A005 exploratory population pilot. Run from the repository root."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import platform
import random

from colony import Colony
from ecology import Ecology

LIMIT = 256


def founders(seed):
    rng = random.Random(seed)
    cells = [(x,y) for x in range(6) for y in range(6)]
    springs = set(rng.sample(cells,18))
    terrain = {p:'spring' if p in springs else 'plain' for p in cells}
    e = Ecology(seed+10000,terrain,{p:1 for p in springs},2)
    for cell in rng.sample(cells,12):
        e.spawn(cell,32,1)
    return Colony(e,seed+20000)


def alive(c):
    return {p['cell']:i for i,p in c.eco.world.people.items() if p['died'] is None}


def budget(c):
    w = c.eco.world
    return sum(c.eco.energy.values())+8*(sum(w.ground.values())+
                                        sum(p['units'] for p in w.people.values()))


def advance(c,n):
    initial = budget(c)
    c.step()
    h = c.eco.world.history[-1]
    if budget(c)!=initial-n+8*h['grown']:
        raise ValueError('Unbalanced step')
    return h


def withheld(snapshot,giver,recipient,history):
    c = Colony.load(snapshot)
    choose = c.choose

    def replace(i):
        action = choose(i)
        if action!=history['events'][i]['intent']:
            raise ValueError('Action replay diverged')
        return ('wait',) if i==giver else action

    c.choose = replace
    h = advance(c,len(alive(c)))
    del c.choose
    if h['priority']!=history['priority'] or h['events'][giver]['intent']!=('wait',):
        raise ValueError('Invalid intervention')
    w = c.eco.world
    while w.tick<LIMIT and w.people[recipient]['died'] is None:
        advance(c,len(alive(c)))
    return w.people[recipient]['died'] or LIMIT+1


def observe(seed,arm,out=None):
    c = founders(seed)
    w = c.eco.world
    depth = dict.fromkeys(w.people,0)
    decisions = meals = attempts = gifts = opportunities = feasible = 0
    pair = None
    while w.tick<LIMIT and (at:=alive(c)):
        if arm=='uniform':
            for i in at.values():
                for verb in c.genes[i]:
                    c.genes[i][verb] = [0.0]*8
        decisions += len(at)
        possible = False
        for (x,y),i in at.items():
            neighbors = [at[p] for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if p in at]
            opportunities += bool(neighbors)
            if w.people[i]['units'] and any(w.people[j]['units']<w.capacity for j in neighbors):
                feasible += 1
                possible = True
        snapshot = c.dump() if possible and arm=='inherited' and pair is None else None
        h = advance(c,len(at))
        for child in h['births']:
            depth[child] = depth[w.people[child]['parents'][0]]+1
        for i in h['priority']:
            event = h['events'][i]
            verb = event['intent'][0]
            meals += verb=='eat' and event['success']
            if verb!='give':
                continue
            attempts += 1
            if event['success']:
                gifts += 1
                if arm=='inherited' and pair is None:
                    recipient = event['intent'][1]
                    other = withheld(snapshot,i,recipient,h)
                    pair = dict(seed=seed,tick=w.tick,giver=i,recipient=recipient,without=other)
    if out is not None and alive(c):
        (out/f'{arm}-{seed}.json').write_text(c.dump()+'\n',encoding='utf8')
    if pair:
        pair['with_transfer'] = w.people[pair['recipient']]['died'] or LIMIT+1
        pair['difference'] = pair['with_transfer']-pair['without']
    return dict(seed=seed,arm=arm,stop=w.tick,alive=len(alive(c)),decisions=decisions,
                births=len(depth)-12,depth=max(depth.values()),meals=meals,
                opportunities=opportunities,feasible=feasible,attempts=attempts,gifts=gifts),pair


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    out = parser.parse_args().output
    out.mkdir(parents=True,exist_ok=False)
    rows,pairs = [],[]
    for seed in range(5000,5064):
        for arm in ('inherited','uniform'):
            row,pair = observe(seed,arm,out)
            rows.append(row)
            if pair:
                pairs.append(pair)
    for name,records,fields in [('worlds',rows,list(rows[0])),
                                ('branches',pairs,'seed tick giver recipient without with_transfer difference'.split())]:
        with (out/(name+'.csv')).open('w',newline='') as f:
            writer = csv.DictWriter(f,fields,lineterminator='\n')
            writer.writeheader()
            writer.writerows(records)
    files = ['agency.py','world.py','ecology.py','colony.py','first_populations.py','FirstPopulations.md']
    hashes = {p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files}
    (out/'manifest.json').write_text(json.dumps(dict(python=platform.python_version(),sha256=hashes),indent=2)+'\n')


if __name__=='__main__':
    main()
