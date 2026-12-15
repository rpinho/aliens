"""Post-failure diagnostic on simulations only. It does not affect any gate."""
from spectrum import *
def diagnostic(m):
    b=np.array([.92,1.34,1.90]);r=np.array([2.95,4.10,4.70])
    rng=np.random.default_rng(38141);N=3000
    grid=predictions(m,b,r);_,temps=library(m)
    chosen=rng.choice(np.flatnonzero((temps>=4000)&(temps<=5000)),size=N)
    rv=rng.integers(5,size=N);eb=rng.integers(15,size=N)
    noise=rng.normal(size=(N,3))*.04
    source=(chosen*5+rv)*len(E)+eb
    tree=cKDTree(grid)
    # Compare the frozen common multiplicative template with addition scaled to
    # each star's own unextinguished 4.70 μm Fnu. Reproduce the former first.
    v=grid[source]+noise+np.log(extra(r)/extra(b))
    dist=tree.query(v,p=np.inf)[0]
    w=np.array([*b,*r])
    s,_=model(m,w)
    add=2*bb(w,800)/bb(4.70,800)
    ratio=1+add/np.exp(s[chosen]-s[chosen,-1:])
    v2=grid[source]+noise+np.log(ratio[:,3:]/ratio[:,:3])
    alter=tree.query(v2,p=np.inf)[0]
    records=[]
    for temp in [0,4000,4250,4500,4750,5000]:
        sel=np.ones(N,bool)if temp==0 else abs(temps[chosen]-temp)<=100
        records.append([m,temp,sum(sel),np.mean(dist[sel]>np.log(1.25)),np.mean(alter[sel]>np.log(1.25))])
    return records
if __name__=='__main__':
    write('diagnosis.csv','method temperature_bin n frozen_recovery additive_recovery',sum([diagnostic(m)for m in MODE],[]))
