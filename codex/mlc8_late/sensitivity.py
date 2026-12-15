from core import *
rng=np.random.default_rng(82711)
n=2048
c=tracks()[0][0]
st=np.full(c.shape,int(np.rint(c.mean())))
curve=c+np.rint(10*((T[12:,None]+X-T[12])/(T[-1]-T[12]))**2).astype(int)
d=np.r_[0,-np.arange(32,261,4),np.arange(32,261,4)]
def positions(k):
    return (np.abs(c[...,None]+d-k[...,None])<=1).sum(axis=1)
amps=np.array([0,.5,1.,1.5,2.5])
weights=np.stack([positions(q)for q in (c,curve,st)])
stats=np.zeros((len(weights),len(amps)),int)
for _ in range(n//32):
    # Non-overlapping windows of three Gaussian pixels per integration, with 16 integrations per scan.
    m=rng.normal(0,np.sqrt(48),size=(32,6,len(d)))
    for j,w in enumerate(weights):
        for i,amp in enumerate(amps):
            v=m+w*amp
            s=v.sum(1);bg=s[:,1:];med=np.median(bg,axis=1);mad=np.median(abs(bg-med[:,None]),axis=1)
            power=(s[:,0]-med)/(mad*1.482602218505602)
            rank=s[:,0]>bg.max(axis=1)
            vote=(v[:,:,0]>np.median(v[:,:,1:],axis=2)).sum(axis=1)
            stats[j,i]+=int(np.sum((power>4)&rank&(vote>=4)))
print('2048 per test, amplitudes',amps.tolist())
print('linear, quadratic offset, stationary',stats.tolist())
assert np.all(stats[:,0]<20) and stats[0,-1]>2020 and np.max(stats[-1,:])<20
