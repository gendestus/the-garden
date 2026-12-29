"""Fixed-size M1 engine. NumPy and PyTorch share the same transition rules."""
import numpy as np

SIDE, N, FOUNDERS = 32, 96, 64
CELLS = SIDE**2
VERBS = ('wait','take','drop','eat','move','give','bud')
DIR = ((1,0),(0,1),(-1,0),(0,-1))
# The policy menu contains four self actions and three masked slots per direction.
MENU = [0,1,2,3]+[4,5,6]*4
TARGETS = [0]*4+[i for i in range(1,5) for _ in range(3)]


def initial(seeds, springs=CELLS//2):
    """Generate geography, initial positions and test weights per seed."""
    rows = []
    for seed in seeds:
        rng = np.random.default_rng(int(seed))
        spring = np.zeros(CELLS,dtype=bool)
        spring[rng.choice(CELLS,springs,replace=False)] = True
        pos = np.zeros(N,dtype=np.int64)
        pos[:FOUNDERS] = rng.choice(CELLS,FOUNDERS,replace=False)
        live = (np.arange(N)<FOUNDERS).astype(np.int64)
        genes = rng.uniform(-1,1,(N,7,8))
        rows.append(dict(spring=spring,ground=spring.astype(np.int64),pos=pos,
                         energy=32*live,pack=live,genes=genes,identity=(np.arange(N)+1)*live,
                         family=(np.arange(N)+1)*live,serial=np.int64(FOUNDERS)))
    return {k:np.stack([r[k] for r in rows]) for k in rows[0]}


def draws(seeds,tick,shape=(7,8)):
    """Address random inputs by world and tick. Restart requires no hidden RNG state."""
    rows = []
    for seed in seeds:
        rng = np.random.default_rng([int(seed),tick,19037])
        rows.append((rng.permutation(N),rng.random(N),rng.normal(0,.1,(N,*shape))))
    return tuple(np.stack(column) for column in zip(*rows))


class Batch:
    def __init__(self,state,device='numpy',tick=0):
        self.device = device
        self.tick = tick
        self.torch = device!='numpy'
        if self.torch:
            import torch
            self.x = torch
        else:
            self.x = np
        self.s = {k:self.array(v) for k,v in state.items()}
        self.b = len(state['energy'])
        self.rows = self.array(np.arange(self.b)[:,None])
        self.ids = self.array(np.arange(N)[None,:])
        self.menu = self.array(np.array(MENU))
        self.target = self.array(np.array(TARGETS))
        self.offset = self.array(np.array([0,SIDE,1,-SIDE,-1]))
        self.decisions = self.s['serial']*0
        self.occupancy = self.decisions*0
        self.births = self.decisions*0

    def array(self,a):
        if self.torch:
            return self.x.as_tensor(a,device=self.device)
        return a

    def host(self,a):
        return a.detach().cpu().numpy() if self.torch else a

    def export(self):
        return {k:self.host(v).copy() for k,v in self.s.items()}

    def sum(self,x):
        return x.sum(dim=1) if self.torch else x.sum(axis=1)

    def scan(self,x):
        return x.long().cumsum(dim=1) if self.torch else x.cumsum(axis=1)

    def fill(self,width,value):
        if self.torch:
            return self.x.full((self.b,width),value,dtype=self.x.long,device=self.device)
        return np.full((self.b,width),value,dtype=np.int64)

    def first(self,keys,rank,valid,width):
        # Priorities are a permutation. Integer minima are order independent.
        out = self.fill(width,N)
        src = self.x.where(valid,rank,N)
        if self.torch:
            out.scatter_reduce_(1,keys,src,reduce='amin',include_self=True)
        else:
            np.minimum.at(out,(self.rows,keys),src)
        return valid & (rank==out[self.rows,keys])

    def cells(self):
        s,ids,r = self.s,self.ids,self.rows
        pos = s['pos']
        live = s['energy']>0
        grid = self.fill(CELLS+N,-1)
        grid[r,self.x.where(live,pos,CELLS+ids)] = ids
        cells = pos[:,:,None]+self.offset
        valid = (cells>=0)&(cells<CELLS)
        valid = valid & ((abs(cells%SIDE-pos[:,:,None]%SIDE)<=1))
        cells = cells%CELLS
        neighbor = grid[r[:,:,None],cells]
        return cells,neighbor,valid

    def score(self, f):
        # Keep the order of scalar additions in Colony.choose.
        w = self.s['genes'][:,:,self.menu,:]
        scores = w[:,:,:,0]
        for j,feature in enumerate(f,1):
            scores = scores+w[:,:,:,j]*feature
        return scores

    def policy(self,coin,cells,neighbor,valid):
        x,s,r = self.x,self.s,self.rows
        idx = self.target
        targets = cells[:,:,idx]
        other = neighbor[:,:,idx]
        occupied = (other>=0)&(idx!=0)
        ok = valid[:,:,idx] & ((self.menu==5)==occupied)
        local = s['ground'][r,s['pos']]>0
        f = (s['energy'][:,:,None]/16.,s['pack'][:,:,None]/2.,local[:,:,None],
             s['ground'][r[:,:,None],targets]>0,occupied,
             x.where(occupied,s['pack'][r[:,:,None],other],0)/2.,
             s['spring'][r[:,:,None],targets])
        scores = self.score(f)
        scores = x.where(ok,scores,-float('inf'))
        peak = x.amax(scores,dim=2,keepdim=True) if self.torch else np.max(scores,axis=2,keepdims=True)
        weights = x.exp(scores-peak)
        cdf = weights.cumsum(dim=2) if self.torch else weights.cumsum(axis=2)
        hit = cdf>coin[:,:,None]*cdf[:,:,-1:]
        if self.torch:
            return hit.long().argmax(dim=2)
        return hit.argmax(axis=2)

    def step(self,noise,forced=None):
        rank,coin,delta = (self.array(v) for v in noise)
        x,r,i,s = self.x,self.rows,self.ids,self.s
        live = s['energy']>0
        pos,pack,en = s['pos'],s['pack'],s['energy']
        ground = s['ground']
        cells,neighbor,valid = self.cells()
        action = self.policy(coin,cells,neighbor,valid) if forced is None else self.array(forced)
        action = x.where(live,action,0)
        verb = self.menu[action]
        d = self.target[action]
        dst = cells[r,i,d]
        target = neighbor[r,i,d]
        # Inventory slots are awarded by priority to takes and gifts together.
        take = (verb==1)&(ground[r,pos]>0)
        give = (verb==5)&(pack>0)&(target>=0)&valid[r,i,d]
        receiver = x.where(give,target,i)
        room = 2-pack[r,receiver]
        eligible = (take|give)&(room>0)
        first = self.first(receiver,rank,eligible,N)
        second = self.first(receiver,rank,eligible & ~first & (room==2),N)
        accepted = first|second
        incoming = self.fill(N,0)
        for win in (first,second):
            # Distinct winners, distinct scratch slots for rejected bidders.
            add = self.fill(2*N,0)
            add[r,x.where(win,receiver,N+i)] = 1
            incoming = incoming+add[:,:N]
        drop = (verb==2)&(pack>0)
        eat = (verb==3)&(pack>0)
        out = (give&accepted)|eat|drop
        inventory = pack+incoming-1*out

        # First settle vacant-cell contests, then cap births in priority order.
        # If a winning bud is over quota, a later move can still use the cell.
        free = valid[r,i,d] & (target<0)
        move = free & (verb==4)
        bud = free & (verb==6)&(en>=16)
        best = self.first(dst,rank,move|bud,CELLS)
        by_rank = self.fill(N,0)
        by_rank[r,rank] = 1*(bud&best)
        ordinal = self.scan(by_rank)[r,rank]
        born = bud & best & (ordinal <= (N-self.sum(live))[:,None])
        # Passive audit masks in starting parent slots. Exclude lost cell contests.
        self.cap_denied = bud & best & ~born
        moved = move & self.first(dst,rank,move|born,CELLS)
        where = x.where(moved,dst,pos)
        energy = en+8*eat-8*born-1*live
        died = live & (energy==0)
        # Start and final occupied cells are unique, including agents dying now.
        change = self.fill(CELLS+N,0)
        change[r,x.where(live,where,CELLS+i)] = 1*drop-1*(take&accepted)+inventory*died
        ground = ground+change[:,:CELLS]
        self.tick += 1
        if self.tick%8==0:
            ground = ground+1*(s['spring']&(ground==0))

        # Birth ordinal maps to an empty starting slot, never a death this step.
        count = self.sum(born)
        vacancy = self.scan(~live)
        child = ~live & (vacancy<=count[:,None])
        parent_at = self.fill(2*N,0)
        parent_at[r,x.where(born,ordinal-1,N+i)] = i
        parent = parent_at[r,x.where(child,vacancy-1,0)]
        new_id = s['serial'][:,None]+vacancy
        child_genes = s['genes'][r,parent]+delta[r,parent]
        self.s = dict(spring=s['spring'],ground=ground,pos=x.where(child,dst[r,parent],where),
                      pack=x.where(died,0,inventory),energy=x.where(child,8,energy),
                      identity=x.where(child,new_id,s['identity']),
                      family=x.where(child,s['family'][r,parent],s['family']),
                      genes=x.where(child[:,:,None,None],child_genes,s['genes']),
                      serial=s['serial']+count)
        self.decisions = self.decisions+self.sum(live)
        self.occupancy = self.occupancy+self.sum(self.s['energy']>0)
        self.births = self.births+count
        return action,accepted|drop|eat|born|moved,died,child,x.where(child,s['identity'][r,parent],0)
