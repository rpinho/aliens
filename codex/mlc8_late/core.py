import numpy as np, itertools,sys,json,hashlib
from pathlib import Path
DF=-2.835503418452676
DT=17.986224128
X=(np.arange(16)-7.5)*DT
S=np.r_[0,-np.arange(32,6049,4),np.arange(32,6049,4)]
EARLY=np.array([101,85,68,51,35,19])
ON=np.array([-7,-46,-84])
T=np.array([6379,6729,7078,7425,7772,8116,8647,9023,9397,9782,10165,10527,10898,11264,11629,12010,12389,12765],float)
PERM=np.array(list(itertools.permutations(range(6))))
SIGNS=np.array(list(itertools.product([-1,1],repeat=6)))
def track(times,bins,forecast):
    dx=times-times.mean()
    slope=np.dot(dx,bins)/np.dot(dx,dx)
    p=bins.mean()+slope*(forecast[:,None]-times.mean()+X)
    c=np.rint(p).astype(int)
    assert np.all(abs(c)<2142)
    return c,slope*DF,p.mean(axis=1)
def tracks():
    return [track(T[:6],EARLY,T[12:]),track(T[[6,8,10]],ON,T[12:])]
def norm(a):
    mid=np.median(a,axis=-1,keepdims=True)
    mad=np.median(abs(a-mid),axis=-1,keepdims=True)
    assert np.isfinite(a).all() and mad.min()>0
    return (a-mid)/(mad*1.482602218505602)
def pools(z,c,off=S):
    b=z.shape[-1]//2+c[...,None]+off
    assert b.min()>=1 and b.max()+1<z.shape[-1]
    return sum(z[np.arange(6)[:,None,None],np.arange(16)[None,:,None],b+d]for d in [-1,0,1]).sum(1)
def score(m):
    y=m.sum(0); bg=y[1:];med=np.median(bg);mad=np.median(abs(bg-med))
    assert mad>0
    v=(y[0]-med)/(mad*1.482602218505602)
    ge=int((bg>=y[0]).sum())
    votes=int((m[:,0]>np.median(m[:,1:],axis=1)).sum())
    return float(v),ge,votes
def shuffles(z,c,seed=908):
    # A six by six table of observed scan versus predicted epochs.
    table=np.empty((6,6))
    for j in range(6):table[:,j]=pools(z,np.repeat(c[j:j+1],6,axis=0),np.array([0]))[:,0]
    scan=table[np.arange(6)[None,:],PERM].sum(axis=-1)
    rng=np.random.default_rng(seed)
    idx=rng.random((4096,6,16)).argsort(axis=2)
    displaced=c[np.arange(6)[None,:,None],idx]+z.shape[-1]//2
    row=sum(z[np.arange(6)[None,:,None],np.arange(16)[None,None,:],displaced+d]for d in [-1,0,1]).sum(axis=(1,2))
    raw=table.diagonal().sum()
    assert np.isclose(raw,scan[0])
    return int((row>=raw-1e-8).sum()), int((scan>=raw-1e-8).sum())
def passing(v,clip,row,scan):
    s,g,n=v
    return bool(s>4 and g==0 and n>=4 and clip>4 and row<=20 and scan<=3)
def assess(z,c):
    m=pools(z,c);v=score(m)
    cl=pools(np.clip(z,-3,3),c);clip=score(cl)[0]
    row,scan=shuffles(z,c)
    return dict(score=round(v[0],6),ge=v[1],votes=v[2],clip=round(clip,6),row_ge=row,scan_ge=scan,pass_gate=passing(v,clip,row,scan),scans=m[:,0].tolist(),clipped=cl[:,0].tolist())
def compare(a,b):
    d=np.array(a['scans'])-b['scans'];dc=np.array(a['clipped'])-b['clipped']
    signed=SIGNS@d
    n=int((signed>=d.sum()-1e-8).sum())
    yes=bool(a['pass_gate'] and d.sum()>0 and dc.sum()>0 and min(d.sum()-d)>0 and n<=3)
    return dict(diff=d.tolist(),total=float(d.sum()),clip=float(dc.sum()),swap_ge=n,wins=yes)
