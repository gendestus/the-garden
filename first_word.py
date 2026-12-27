"""G003-E. A single translated mark and matched spatial probes."""
import numpy as np

from commons import Commons, N, stream
from silence import choose

TARGET = {3405:6, 3403:8}
COMMON = {3405:7, 3403:4}
FULL = np.array([0,2,3,7,1,6,8,5,4])
WINDOW = 32
METRICS = ['toward_sender','away_sender','toward_site','away_site','moved',
           'entered','harvested','shared','sender_ticks','receiver_ticks','sender_remaining','receiver_remaining']


def dictionaries(pairs):
    identity = np.arange(9)
    single = np.stack([identity,identity])
    single[0,6], single[1,8] = 8,6
    maps = {'raw':np.stack([identity,identity]), 'single':single}

    def add(name, forward):
        maps[name] = np.stack([forward,np.argsort(forward)])

    def break_link(x,j):
        y = x.copy()
        y[6],y[j] = x[j],x[6]
        return y

    add('full',FULL)
    others = [i for i in range(1,9) if i!=6]
    for j in others:
        add(f'broken{j}',break_link(FULL,j))
    rng = np.random.default_rng(3502)
    for i in range(pairs):
        x = np.insert(rng.permutation(np.arange(1,8)),5,8)
        x = np.r_[0,x]
        add(f'with{i}',x)
        add(f'without{i}',break_link(x,rng.choice(others)))
    return maps


def route(w,marks,tie):
    distance = abs(w.pos[:,:,None]-w.pos[:,None,:]).sum(3)
    eligible = (distance>0)&(distance<=4)&((marks>0)&(w.energy>0))[:,None,:]
    source = np.where(eligible,distance+tie,10).argmin(2)
    return source,np.where(eligible.any(2),marks[w.rows,source],0)


def translate(raw,source,maps,reverse):
    side = (np.arange(N)>=N//2).astype(int)
    cross = (source//(N//2)!=side)&(raw>0)
    # The receiver's opposite half determines the source language.
    direction = (1-side)^int(reverse)
    return np.where(cross,maps[direction,raw],raw)


def contact(weights,reverse,maps,count,split,ticks):
    w = Commons(count,3502,split,0)
    tie = stream(3502,split,0,2)
    memory = np.zeros((count,N,13))
    changed = np.zeros(count,int)
    for _ in range(ticks):
        if not w.energy.any():
            break
        a,m,memory = choose(w,memory,*weights[::(-1 if reverse else 1)])
        source,raw = route(w,m,tie.random((count,N,N)))
        w.step(a,m,'free')
        raw = np.where(w.energy>0,raw,0)
        np.testing.assert_array_equal(w.inbox,raw)
        w.inbox = translate(raw,source,maps,reverse)
        changed += (w.inbox!=raw).sum(1)
    return np.column_stack([w.lifetime.mean(1),w.stats['joint63'],changed])


def outcomes(pos,energy,wins,t,i,r,s,site,anchor,location):
    """Decision t follows delivery. Compare to fixed emission coordinates."""
    j = np.arange(WINDOW)[:,None]+t
    start = pos[t,i,r]
    end = pos[t+1,i,r]
    def dist(a,b):
        return abs(a-b).sum(-1)
    ds = dist(end,anchor)-dist(start,anchor)
    dr = dist(end,location)-dist(start,location)
    got = wins[j,i,r]==site
    shared = got & (wins[j,i,s]==site)
    remaining = (energy[1:]>0).sum(0)
    return np.column_stack([ds<0,ds>0,dr<0,dr>0,(start!=end).any(1),
        ((dist(pos[j,i,r],location)>1)&(dist(pos[j+1,i,r],location)<=1)
         &(energy[j+1,i,r]>0)).any(0),
        got.any(0),shared.any(0),(energy[j+1,i,s]>0).sum(0),(energy[j+1,i,r]>0).sum(0),
        np.maximum(0,remaining[i,s]-t),np.maximum(0,remaining[i,r]-t)])


def spatial(seed,x,count,split,ticks,kind,arm):
    w = Commons(count,seed,split,0)
    tie = stream(seed,split,0,2)
    memory = np.zeros((count,N,13))
    pos = np.zeros((ticks+1,count,N,2),int)
    energy = np.zeros((ticks+1,count,N),int)
    wins = np.full((ticks,count,N),-1,int)
    selected = np.zeros(count,bool)
    events = []
    totals = np.zeros((count,4),int)
    pos[0],energy[0] = w.pos,w.energy
    for k in range(ticks):
        if not w.energy.any():
            break
        action,marks,memory = choose(w,memory,x,None)
        source,raw = route(w,marks,tie.random((count,N,N)))
        site = w.zone[w.rows,w.flat(w.pos)]
        ripe = (site>=0)&(w.ready[w.rows,site]<=k)&(w.need[w.rows,site]>1)
        w.step(action,marks,'free')
        pos[k+1],energy[k+1] = w.pos,w.energy
        wins[k] = np.where(w.energy>energy[k]-1,site,-1)
        np.testing.assert_array_equal(w.inbox,np.where(w.energy>0,raw,0))
        if k+1+WINDOW>ticks:
            continue
        if kind=='beacon':
            if k!=31:
                continue
            # A virtual point at a ripe joint site, no body or harvest rights.
            d = abs(w.pos[:,:,None]-w.sites[:,None]).sum(3)
            valid = (d>=2)&(d<=4)&(w.ready[:,None]<=k+1)&(w.need[:,None]>1)
            i = np.flatnonzero(valid.any((1,2)))
            r,z = np.unravel_index(valid[i].reshape(len(i),N*36).argmax(1),(N,36))
            s = r  # placeholder, sender outcomes omitted
            anchor = w.sites[i,z]
        else:
            target = (w.inbox==TARGET[seed])
            joint = ripe[w.rows,source]
            relevant = target & joint
            z0 = site[w.rows,source]
            outside = abs(w.pos-w.sites[w.rows,z0]).sum(2)>1
            available = w.ready[w.rows,z0]<=k+1
            eligible = relevant & outside & available & (w.energy[w.rows,source]>0)
            totals += np.column_stack([mask.sum(1) for mask in
                                       (target,relevant,eligible,w.inbox>0)])
            if kind=='all':
                i,r = np.where(target)
            else:
                i = np.flatnonzero(~selected & eligible.any(1))
                r = eligible[i].argmax(1)
            s = source[i,r]
            z = np.where(joint[i,r],site[i,s],-2)
            anchor = pos[k,i,s]
        if not len(i):
            continue
        selected[i] = True
        if arm!='natural':
            w.inbox[i,r] = {'target':TARGET[seed],'silent':0,'common':COMMON[seed]}[arm]
        events.append(np.column_stack([np.full(len(i),k+1),i,r,s,z,anchor]))
    if not events:
        return ([] if kind!='all' else np.zeros((count,len(METRICS)),int).tolist()),totals
    t,i,r,s,z,row,col = np.vstack(events).T
    values = outcomes(pos,energy,wins,t,i,r,s,z,np.stack([row,col],1),w.sites[i,z])
    if kind=='all':
        values[np.ix_(z<0,[2,3,5,6,7])] = 0
        sums = np.zeros((count,len(METRICS)),int)
        np.add.at(sums,i,values)
        return sums.tolist(),totals
    records = []
    for n,v in enumerate(values.tolist()):
        if z[n]<0:
            for index in (2,3,5,6,7):
                v[index] = None
        if kind=='beacon':
            v[0]=v[1]=v[7]=v[8]=v[10]=None
        records.append([int(i[n]),int(t[n]),int(r[n]),int(s[n]) if kind!='beacon' else None,
                        int(z[n]) if z[n]>=0 else None,*v])
    return records,totals
