"""Recover the youngest survivor and its founding ancestor from each inherited survivor world."""
from pathlib import Path
import json

from first_populations import Colony, founders, alive


def panel():
    rows = {}
    for seed in (5010,5034,6206):
        c = founders(seed)
        for _ in range(256):
            c.step()
        if seed!=6206:
            saved = Path(f'artifacts/A005-pilot/inherited-{seed}.json').read_text()
            if Colony.load(saved).dump()!=c.dump():
                raise ValueError('Pilot checkpoint mismatch')
        people = c.eco.world.people
        child = max(alive(c).values(),key=lambda i:(people[i]['born'],int(i[1:])))
        line = [child]
        while people[line[-1]]['parents']:
            line.append(people[line[-1]]['parents'][0])
        rows[seed] = dict(line=line,born=[people[i]['born'] for i in line],
                          descendant=c.genes[child],ancestor=c.genes[line[-1]])
    return rows


if __name__=='__main__':
    print(json.dumps(panel(),indent=2))
