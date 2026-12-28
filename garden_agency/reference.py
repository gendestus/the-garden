"""Scalar parity oracle retaining the original Agency rules and policy."""
from bisect import bisect_right
from itertools import accumulate

import numpy as np

from colony import Colony
from ecology import Ecology
from .batch import SIDE, N, VERBS, DIR, MENU, TARGETS


class Choice:
    def __init__(self,u):
        self.u = u

    def choices(self,actions,weights,k):
        cdf = list(accumulate(weights))
        return [actions[bisect_right(cdf,self.u*cdf[-1],0,len(cdf)-1)]]


class Priority:
    def __init__(self,order):
        self.order = order

    def shuffle(self,items):
        items[:] = self.order


class Reference:
    def __init__(self,state,tick=0):
        self.s = {k:v.copy() for k,v in state.items()}
        self.tick = tick
        self.decisions = np.zeros(len(state['pos']),dtype=np.int64)
        self.occupancy = self.decisions.copy()
        self.births = self.decisions.copy()
        self.cols = []
        for b in range(len(self.decisions)):
            terrain = {divmod(i,SIDE):'spring' if spring else 'plain'
                       for i,spring in enumerate(state['spring'][b])}
            ground = {divmod(i,SIDE):int(v) for i,v in enumerate(state['ground'][b]) if v}
            e = Ecology(0,terrain,ground,2)
            e.world.tick = tick
            for i in np.flatnonzero(state['energy'][b]):
                e.world._next = int(state['identity'][b,i])
                e.spawn(divmod(int(state['pos'][b,i]),SIDE),state['energy'][b,i],
                        int(state['pack'][b,i]))
            e.world._next = int(state['serial'][b])+1
            c = Colony(e,0)
            for i in np.flatnonzero(state['energy'][b]):
                c.genes['p'+str(state['identity'][b,i])] = dict(zip(VERBS,state['genes'][b,i].tolist()))
            self.cols.append(c)

    def step(self,noise,forced=None):
        ranks,coins,delta = noise
        s = self.s
        code = np.zeros_like(ranks)
        success,dead,child = [np.zeros_like(code,dtype=bool) for _ in range(3)]
        parents = code.copy()
        for b,c in enumerate(self.cols):
            w = c.eco.world
            slots = {'p'+str(s['identity'][b,i]):int(i) for i in np.flatnonzero(s['energy'][b])}
            order = sorted(slots,key=lambda pid:ranks[b,slots[pid]])
            vacancy = list(np.flatnonzero(s['energy'][b]==0))
            at = {w.people[p]['cell']:p for p in slots}
            choices = {}
            claimed = set()
            buds = 0
            for pid in order:
                i = slots[pid]
                a = w.people[pid]['cell']
                if forced is None:
                    c._rng = Choice(coins[b,i])
                    act = c.choose(pid)
                    if act[0]=='give':
                        cell = w.people[act[1]]['cell']
                        direction = DIR.index((cell[0]-a[0],cell[1]-a[1]))
                        code[b,i] = 5+3*direction
                    elif len(act)==3:
                        code[b,i] = VERBS.index(act[0])+3*DIR.index(act[1:])
                    else:
                        code[b,i] = VERBS.index(act[0])
                else:
                    k = code[b,i] = forced[b,i]
                    verb = VERBS[MENU[k]]
                    dx,dy = DIR[TARGETS[k]-1]
                    act = (verb,)
                    if verb=='give':
                        act = ('give',at.get((a[0]+dx,a[1]+dy),'missing'))
                    if verb in ('move','bud'):
                        act = (verb,dx,dy)
                if act[0] in ('move','bud'):
                    dest = (a[0]+act[1],a[1]+act[2])
                    if act[0]=='bud' and (c.eco.energy[pid]<16 or buds>=len(vacancy)):
                        act = ('wait',)
                    elif dest in w.terrain and dest not in at and dest not in claimed:
                        claimed.add(dest)
                        buds += act[0]=='bud'
                choices[pid] = act
            w._rng = Priority(order)
            c.eco.step(choices)
            h = w.history.pop()
            for pid,i in slots.items():
                success[b,i] = h['events'][pid]['success']
                dead[b,i] = w.people[pid]['died'] is not None
            for i,pid in zip(vacancy,h['births']):
                j = slots[w.people[pid]['parents'][0]]
                slots[pid] = i
                child[b,i] = True
                parents[b,i] = s['identity'][b,j]
                s['identity'][b,i] = int(pid[1:])
                s['family'][b,i] = s['family'][b,j]
                s['genes'][b,i] = s['genes'][b,j]+delta[b,j]
                c.genes[pid] = dict(zip(VERBS,s['genes'][b,i].tolist()))
            s['serial'][b] += len(h['births'])
            for pid,i in slots.items():
                x,y = w.people[pid]['cell']
                s['pos'][b,i] = SIDE*x+y
                s['pack'][b,i] = w.people[pid]['units']
                s['energy'][b,i] = c.eco.energy[pid]
            if w.tick%8==0:
                for cell,label in w.terrain.items():
                    if label=='spring' and not w.ground.get(cell):
                        w.ground[cell] = 1
            s['ground'][b].fill(0)
            for (x,y),amount in w.ground.items():
                s['ground'][b,x*SIDE+y] = amount
            self.decisions[b] += len(order)
            self.occupancy[b] += np.count_nonzero(s['energy'][b])
            self.births[b] += len(h['births'])
        self.tick += 1
        return code,success,dead,child,parents
