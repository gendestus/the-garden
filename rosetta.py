"""G003-D. Frozen decision probes and cross-population routing."""
from copy import deepcopy
from types import SimpleNamespace

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.special import softmax, expit

from commons import Commons, N, TICKS, stream
from island_policy import FEATURES, features
from silence import choose

POPS = (3405,3403)
ACTIONS = ['stay','up','down','left','right','eat']
WORDS = ['silence']+[f'mark{i}' for i in range(1,9)]


def probabilities(x, cells, energy, inbox, memory):
    view = SimpleNamespace(energy=energy, inbox=inbox)
    inputs, geo, _ = features(view,cells,memory)
    logits = inputs @ x[:-4].reshape(FEATURES,15)
    logits[:,:,1:5] += geo @ x[-4:-1]
    logits[:,:,5] += x[-1]*inputs[:,:,2]
    talk = expit(logits[:,:,6:7])
    return np.concatenate([softmax(logits[:,:,:6],axis=2),1-talk,
                           talk*softmax(logits[:,:,7:],axis=2)],axis=2)


def contexts(x):
    # A synthetic two-decision observation grid, independent of test islands.
    grid = np.array(list(np.ndindex(2,2,2,2,9)))
    previous, food, neighbor, high, heard = grid.T
    cells = np.ones((len(grid),1,25),int)
    cells[:,0,13] |= 4*neighbor
    energy = (20+60*high)[:,None]
    prior = SimpleNamespace(energy=energy+1,inbox=np.zeros_like(energy))
    cells[:,0,12] |= 2*previous
    _,_,memory = features(prior,cells,np.zeros((len(grid),1,13)))
    cells[:,0,12] = 1+2*food
    return grid, probabilities(x,cells,energy,heard[:,None],memory)[:,0]


def dictionary(left,right):
    # Match changes in action probabilities relative to no message.
    def effects(x):
        p = contexts(x)[1][:,:6].reshape(-1,9,6)
        return (p[:,1:]-p[:,:1]).transpose(1,0,2).reshape(8,-1)
    a,b = effects(left),effects(right)
    cost = ((a[:,None]-b[None,:])**2).mean(2)
    _,order = linear_sum_assignment(cost)
    return np.r_[0,order+1],cost


def probes(seed,x,count,split):
    original = Commons(count,seed,split,0)
    trace = np.zeros((count,N,13))
    for _ in range(32):
        action,marks,trace = choose(original,trace,x,None)
        original.step(action,marks,'free')
    rows = np.arange(count)
    site = original.zone[original.rows,original.flat(original.pos)]
    ripe = (site>=0) & (original.ready[original.rows,site]<=original.tick)
    focal = (ripe & (original.need[original.rows,site]>1)).argmax(1)
    idx = (rows,focal)
    for word in range(9):
        w, memory = deepcopy(original),trace.copy()
        w.inbox[idx] = word
        p = probabilities(x,w.observe(),w.energy,w.inbox,memory)[idx]
        meals = np.zeros(count,int)
        stationary = np.zeros(count,int)
        speaking = np.zeros(count,int)
        waiting = np.zeros(count,int)
        for t in range(32):
            old = w.energy[idx]
            pos = w.pos[idx]
            current = w.zone[rows,w.flat(pos)]
            available = (current>=0) & (w.need[rows,current]>1) & (w.ready[rows,current]<=w.tick)
            action,marks,memory = choose(w,memory,x,None)
            w.step(action,marks,'free')
            if not t:
                first = action[idx]
            stayed = (w.pos[idx]==pos).all(1) & (old>0)
            stationary += stayed
            waiting += stayed & available & (w.ready[rows,current]<=w.tick)
            meals += (old>0) & (w.energy[idx]>old-1)
            speaking += (old>0) & (marks[idx]>0)
        for j in rows:
            yield [seed,j,int(focal[j]),int(ripe[idx][j] and original.need[j,site[idx][j]]>1),
                   int(original.inbox[idx][j]),word,*p[j],first[j],stationary[j],waiting[j],
                   speaking[j],meals[j]]


def translate(w, marks, tie, mapping):
    # Compute the original router's nearest speaker before movement.
    d = abs(w.pos[:,:,None]-w.pos[:,None,:]).sum(3)
    possible = (d>0) & (d<=4) & ((marks>0)&(w.energy>0))[:,None,:]
    source = np.where(possible,d+tie,10).argmin(2)
    side = np.arange(N)>=N//2
    foreign = possible.any(2) & ((source>=N//2)!=side)
    raw = np.where(possible.any(2),marks[w.rows,source],0)
    mapped = np.where(side,mapping[raw],np.argsort(mapping)[raw])
    return raw,np.where(foreign,mapped,raw),foreign


def simulate(seed,split,x,count,guest=None,mapping=None,silent=False,tape=None,
             replace=(0,0),record=False,ticks=TICKS):
    w = Commons(count,seed,split,0)
    memory = np.zeros((count,N,13))
    tie = stream(seed,split,0,2)
    track = np.zeros((ticks,count,N),np.int8) if record else None
    frames = []
    foreign = np.zeros(count,int)
    changes = np.zeros(count,int)
    for t in range(ticks):
        alive = w.energy>0
        if not alive.any():
            break
        action,marks,next_memory = choose(w,memory,x,guest)
        marks = np.where(alive,marks,0)
        if tape is not None:
            marks = np.where(alive,tape[t],0)
            mask = (marks==replace[0]) & alive
            if replace[0]!=replace[1]:
                changes += mask.sum(1)
            marks[mask] = replace[1]
        if silent:
            marks.fill(0)
        if mapping is not None:
            raw,mapped,cross = translate(w,marks,tie.random((count,N,N)),mapping)
        if record:
            track[t] = marks
            if alive[0].any():
                cells = w.observe()[:1]
                p = probabilities(x,cells,w.energy[:1],w.inbox[:1],memory[:1])[0,:,:6]
                frames.append(dict(pos=w.pos[0].tolist(),energy=w.energy[0].tolist(),
                    cells=cells[0].tolist(),ripe=(w.ready[0]<=t).tolist(),
                    heard=w.inbox[0].tolist(),sent=marks[0].tolist(),act=action[0].tolist(),
                    prob=p.round(4).tolist()))
        memory = next_memory
        w.step(action,marks,'free')
        if mapping is not None:
            live = w.energy>0
            if not np.array_equal(w.inbox,np.where(live,raw,0)):
                raise ValueError('Routing mismatch')
            foreign += (live & cross).sum(1)
            changes += (live & (mapped!=raw)).sum(1)
            w.inbox = np.where(live,mapped,0)
    data = np.column_stack((w.lifetime.mean(1),w.stats['joint63'],w.stats['meals'],
                            w.stats['emitted'],foreign,changes))
    return data,track,dict(sites=w.sites[0].tolist(),kind=w.kind[0].tolist(),frames=frames)
