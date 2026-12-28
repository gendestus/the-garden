"""Independent A006 replay with exploratory population and lineage counts."""
import csv
import random
from pathlib import Path

from first_populations import founders


def audit(folder,output):
    with (folder/'worlds.csv').open() as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=512:
        raise ValueError('Expected 256 pairs')
    results = []
    for j,row in enumerate(rows):
        seed,mode = 6000+j//2,('inherit','redraw')[j%2]
        c = founders(seed)
        w = c.eco.world
        rng = random.Random(seed+30000)
        levels = dict.fromkeys(w.people,0)
        if j%2==0:
            start = c.dump()
            prefix = []
        elif start!=c.dump():
            raise ValueError('Different founders')
        first = None
        while any(p['died'] is None for p in w.people.values()) and w.tick<256:
            c.step()
            if first is None:
                if mode=='inherit':
                    prefix.append(c.dump())
                elif c.dump()!=prefix[w.tick-1]:
                    raise ValueError('History changed before redraw')
            for child in w.history[-1]['births']:
                first = first or w.tick
                levels[child] = 1+levels[w.people[child]['parents'][0]]
                if mode=='redraw':
                    for key in ('wait','take','drop','eat','move','give','bud'):
                        c.genes[child][key] = [2*rng.random()-1 for _ in range(8)]
        living = [i for i,p in w.people.items() if p['died'] is None]
        decisions = sum(len(h['events']) for h in w.history)
        expected = [seed,mode,w.tick,len(living),decisions,len(levels)-12,first or '']
        if list(row.values())!=list(map(str,expected)):
            raise ValueError((row,expected))
        last_founder = max(p['died'] or 257 for p in w.people.values() if not p['parents'])
        results.append([seed,mode,max(levels.values()),sum(g>=2 for g in levels.values()),
                        last_founder,max(0,w.tick-last_founder)])
    with output.open('x',newline='') as f:
        writer = csv.writer(f,lineterminator='\n')
        writer.writerow(['seed','mode','deepest','grandchildren_or_later','last_founder_end','ticks_without_founders'])
        writer.writerows(results)


if __name__=='__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--output',type=Path,required=True)
    audit(Path('artifacts/A006'),parser.parse_args().output)
