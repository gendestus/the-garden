"""G003-F · One natural delivery, several futures."""
from copy import deepcopy

import numpy as np

from commons import Commons, N, TICKS, stream
from first_word import COMMON, TARGET, route
from silence import choose

HORIZONS = (1,4,16,32,64,128)
PERSONAL = ('live','meals','moves','new_cells','discoveries','failures','repeats','crowding')
GLOBAL = ('harvests','joint','sites_used','ripe_ticks','new_ground','new_food','excess','collisions')
ROLES = ('sender','receiver','others','population')
FIELDS = [*GLOBAL,*(f'{role}_{m}' for role in ROLES for m in PERSONAL)]
MIXED = 3503


def labels(seed):
    if seed == MIXED:
        return ('target','raw','silent')
    return ('target','silent','common')


class Orchard:
    def __init__(self,seed,index,split,policies):
        self.w = w = Commons(1,seed,split,index)
        self.tie = stream(seed,split,index,2)
        self.select = stream(seed,split,index,80)
        self.start = int(self.select.integers(32,257))
        self.memory = np.zeros((1,N,13))
        self.seed = seed
        self.languages = np.full(N,seed)
        if seed == MIXED:
            self.languages[:8],self.languages[8:] = ((3405,3403) if index%2==0 else (3403,3405))
        self.controllers = (policies[self.languages[0]],policies[self.languages[-1]] if seed==MIXED else None)
        self.visited = np.zeros((N,w.field.shape[1]),bool)
        self.visited[np.arange(N),w.flat(w.pos[0])] = True
        self.seen = np.zeros((N,w.sites.shape[1]),bool)
        self.last_fail = np.full(N,-1)
        self.reset()

    def reset(self):
        self.personal = {k:np.zeros(N,int) for k in PERSONAL}
        self.total = dict.fromkeys(GLOBAL,0)
        self.used = np.zeros_like(self.seen[0])

    def advance(self, selecting=False):
        w = self.w
        alive = w.energy[0]>0
        old = w.energy[0].copy()
        pos = w.pos[0].copy()
        site = w.zone[0,w.flat(pos)]
        ripe = w.ready[0]<=w.tick
        near = alive & (site>=0) & ripe[site]
        occupants = np.bincount(site[near],minlength=len(ripe))
        crowded = occupants>w.need[0]
        seen = (abs(pos[:,None]-w.sites[0]).max(2)<=2) & alive[:,None] & ripe
        self.personal['discoveries'] += (seen & ~self.seen).sum(1)
        self.total['new_food'] += int((seen.any(0) & ~self.seen.any(0)).sum())
        self.seen |= seen
        action,marks,self.memory = choose(w,self.memory,*self.controllers)
        if selecting:
            source,raw = route(w,marks,self.tie.random((1,N,N)))
        contests = int(w.stats['contests'][0])
        w.step(action,marks,'free')
        picked = w.ready[0]==w.tick+31
        failed = near & (action[0]==5) & ~picked[site]
        self.personal['repeats'] += failed & (self.last_fail==site)
        self.last_fail = np.where(failed,site,-1)
        self.personal['failures'] += failed
        self.personal['live'] += w.energy[0]>0
        self.personal['meals'] += (w.energy[0]>old-1) & alive
        self.personal['crowding'] += near & crowded[site]
        self.personal['moves'] += (pos!=w.pos[0]).any(1)
        cells = w.flat(w.pos[0])
        slots = np.arange(N)
        self.personal['new_cells'] += alive & ~self.visited[slots,cells]
        self.total['new_ground'] += int((~self.visited[:,np.unique(cells[alive])].any(0)).sum())
        self.visited[slots[alive],cells[alive]] = True
        self.used |= picked
        self.total['sites_used'] = int(self.used.sum())
        self.total['harvests'] += int(picked.sum())
        self.total['joint'] += int((picked & (w.need[0]>1)).sum())
        self.total['ripe_ticks'] += int(ripe.sum())
        self.total['excess'] += int(np.maximum(occupants-w.need[0],0).sum())
        self.total['collisions'] += int(w.stats['contests'][0])-contests
        if selecting:
            if not np.array_equal(w.inbox,np.where(w.energy>0,raw,0)):
                raise ValueError('Router mismatch')
            return source[0]

    def find(self):
        w = self.w
        while w.tick < TICKS-max(HORIZONS) and w.energy.any():
            sender = self.advance(True)
            if w.tick<self.start:
                continue
            language = self.languages[sender]
            eligible = (w.inbox[0]==np.where(language==3405,6,8)) & (w.energy[0,sender]>0)
            if self.seed==MIXED:
                eligible &= language!=self.languages
            slots = np.flatnonzero(eligible)
            if len(slots):
                self.receiver = r = int(self.select.choice(slots))
                self.sender = s = int(sender[r])
                self.raw = int(w.inbox[0,r])
                self.target = TARGET[self.languages[r]]
                return [self.start,w.tick,s,r,int(self.languages[s]),int(self.languages[r]),
                        self.raw,self.target,int(self.last_fail[r]>=0),int(w.energy[0,s]),
                        int(w.energy[0,r]),int((w.energy>0).sum())]
        return None

    def branch(self,arm):
        state = deepcopy(self)
        state.reset()
        s,r = self.sender,self.receiver
        word = dict(target=self.target,raw=self.raw,silent=0,common=COMMON[self.languages[r]])[arm]
        state.w.inbox[0,r] = word
        summary,ledger = [],[]
        others = (np.arange(N)!=s)&(np.arange(N)!=r)
        for tick in range(1,max(HORIZONS)+1):
            state.advance()
            if tick not in HORIZONS:
                continue
            group = np.column_stack([state.personal[k] for k in PERSONAL])
            values = [*group[s],*group[r],*group[others].sum(0),*group.sum(0)]
            summary.append([arm,tick,*[state.total[k] for k in GLOBAL],*map(int,values)])
            ledger.append(group[:,:2].tolist())
        return summary,ledger
