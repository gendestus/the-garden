"""G003-G. Trace both sides of a delivery and intervene on the first action."""
from collections import deque
from copy import deepcopy

import numpy as np

from first_word import route
from restless import MIXED, Orchard
from silence import choose

AFTER = 32
ARMS = ('target','silent','restore','block','north','south','west','east')
METRICS = ('distance sender_move receiver_move sender_failed receiver_failed '
           'sender_sent receiver_sent pair_delivery sender_meal receiver_meal '
           'others_meals shared separate triple joined exchanged meals').split()


def override(arm, planned, reference):
    if reference not in (1,2,3,4):
        return planned
    if arm=='restore':
        return reference
    if arm=='block':
        return 0
    if arm in ARMS[4:]:
        return ARMS.index(arm)-3
    return planned


class Trace(Orchard):
    def __init__(self,*args):
        super().__init__(*args)
        self.frames = deque(maxlen=9)
        self.last_frame = None

    def advance(self, selecting=False, arm='target', reference=None):
        w = self.w
        pos,old = w.pos[0].copy(),w.energy[0].copy()
        alive = old>0
        site = w.zone[0,w.flat(pos)]
        ripe = w.ready[0]<=w.tick
        heard = w.inbox[0].copy()
        action,marks,self.memory = choose(w,self.memory,*self.controllers)
        if reference is not None:
            r = self.receiver
            action[0,r] = override(arm,int(action[0,r]),reference)
        source,raw = route(w,marks,self.tie.random((1,len(old),len(old))))
        w.step(action,marks,'free')
        if not np.array_equal(w.inbox,np.where(w.energy>0,raw,0)):
            raise ValueError('Router mismatch')
        picked = w.ready[0]==w.tick+31
        failed = alive & (site>=0) & ripe[site] & (action[0]==5) & ~picked[site]
        self.last_fail = np.where(failed,site,-1)
        won = np.where(alive & (w.energy[0]>old-1),site,-1)
        frame = dict(pos=pos.tolist(),end=w.pos[0].tolist(),energy=old.tolist(),
                     ready=np.flatnonzero(ripe).tolist(),heard=heard.tolist(),
                     sent=np.where(alive,marks[0],0).tolist(),act=np.where(alive,action[0],-1).tolist(),
                     source=np.where(w.inbox[0]>0,source[0],-1).tolist(),
                     failed=failed.tolist(),won=won.tolist(),zone=site.tolist())
        if selecting:
            self.frames.append(frame)
        self.last_frame = frame
        return source[0]

    def future(self,arm,reference=None):
        state = deepcopy(self)
        word = 0 if arm in ('silent','restore') else self.raw if arm=='raw' else self.target
        state.w.inbox[0,self.receiver] = word
        frames = []
        for i in range(AFTER):
            state.advance(arm=arm,reference=reference if i==0 else None)
            frames.append(state.last_frame)
        return frames


def metrics(f,s,r,initial):
    p,q = f['end'][s],f['end'][r]
    a,b = f['won'][s],f['won'][r]
    both = a>=0 and b>=0
    shared = both and a==b
    helpers = [j for j,z in enumerate(f['won']) if shared and z==a and j not in (s,r)]
    joined = any(initial['zone'][j]!=a for j in helpers)
    meals = sum(z>=0 for z in f['won'])
    alive = f['energy'][s]>0 and f['energy'][r]>0
    exchanged = alive and p==initial['pos'][r] and q==initial['pos'][s]
    return [sum(abs(i-j) for i,j in zip(p,q)) if alive else None,
            int(p!=f['pos'][s]),int(q!=f['pos'][r]),int(f['failed'][s]),int(f['failed'][r]),
            int(f['sent'][s]>0),int(f['sent'][r]>0),
            int(f['source'][s]==r or f['source'][r]==s),int(a>=0),int(b>=0),
            meals-int(a>=0)-int(b>=0),int(shared),int(both and not shared),
            int(bool(helpers)),int(joined),int(exchanged),meals]


def window(frames,s,r,h):
    # Attribute new partners and disjoint resource sets over the whole window.
    a,b = [{f['won'][slot] for f in frames[:h] if f['won'][slot]>=0} for slot in (s,r)]
    meals = [f['won'] for f in frames[:h]]
    shared = sum(w[s]>=0 and w[s]==w[r] for w in meals)
    return [shared,int(bool(a and b and a.isdisjoint(b))),
            sum(w[s]>=0 for w in meals)+sum(w[r]>=0 for w in meals),
            sum(z>=0 for w in meals for z in w)]


def replaced(target,control,s,r,h):
    # Strict replacement at a matched site within the window, even if timing differs.
    def rosters(frames):
        return {z:{j for j,v in enumerate(f['won']) if v==z}
                for f in frames[:h] for z in set(f['won']) if z>=0}
    a,b = rosters(target),rosters(control)
    pair = {s,r}
    return sum(len((b[z]-a[z])-pair) for z in a.keys() & b.keys()
               if (a[z]-b[z]) & pair)


def encounter(seed,index,split,policies):
    world = Trace(seed,index,split,policies)
    event = world.find()
    if event is None:
        return dict(start=world.start)
    s,r = world.sender,world.receiver
    prefix = list(world.frames)
    if len(prefix)!=9 or prefix[-1]['source'][r]!=s:
        raise ValueError('Missing transmission')
    paths = {'target':world.future('target')}
    reference = paths['target'][0]['act'][r]
    for arm in ARMS[1:]+(('raw',) if seed==MIXED else ()):
        paths[arm] = world.future(arm,reference)
    return dict(event=event,sites=world.w.sites[0].tolist(),need=world.w.need[0].tolist(),
                prefix=prefix,paths=paths)
