from itertools import product
from pathlib import Path
import sys,json
import numpy as np
DF=-2.835503418452676
T=np.array([6379,6729,7078,7425,7772,8116,8647,9023,9397,9782,10165,10527,10898,11264,11629,12010,12389,12765],float)-8647
TRAIN=np.array([6,8,10]);ON=T[TRAIN]
X=T[:,None]+np.arange(-15,16,2)*17.986224128/2
H=np.column_stack([np.ones(3), ON]);A=np.linalg.pinv(H)
D=np.r_[0,np.arange(-6048,-31,4),np.arange(32,6049,4)]
SEQ={'early':np.arange(6),'late':np.arange(12,18),'off':np.array([7,9,11])}
def gate(k,r):
    co=k@A.T
    fits=np.max(np.abs(k-co@H.T),axis=-1)<2
    local=np.max(np.abs(r-co[...,1,None]*DF),axis=-1)<=.03
    return fits&local
def predict(k):
    co=k@A.T
    return co[...,0,None,None]+co[...,1,None,None]*X
def valid(f,w=3):
    x=np.rint(f)+8192
    return x.min()>=6048+w//2 and x.max()<16384-6048-w//2
def peak_gate(s):
    return np.all((s[:,6]>10)&(s[:,6]>np.max(np.delete(s,6,axis=1),axis=1)))
def controls():
    rng=np.random.default_rng(333)
    v=rng.uniform(-.29,.29,2048)
    y=rng.uniform(-320,320,2048)
    k=y[:,None]+ON*v[:,None]/DF
    r=np.broadcast_to(v[:,None],k.shape)
    assert gate(k,r).all()
    damaged=k.copy();damaged[:,1]+=rng.choice([-4,4],len(k))
    assert not gate(damaged,r).any()
    assert not gate(k,r+.04).any()
    perm=k.copy();perm[:,1]=rng.permutation(k[:,1])
    pairs=gate(perm,r).sum()
    swapped=gate(k[:,::-1],r).sum()
    print('2048 injected, shifted, rate-corrupt, random pairs, time-reversed',len(k),0,0,pairs,swapped)
    q=np.rint(k);assert gate(q,r).all()
    truth=np.rint(predict(k));est=np.rint(predict(q))
    for name,ix in SEQ.items():
        err=np.abs(truth[:,ix]-est[:,ix]).max(axis=(1,2))
        print(name,'2048 perfect lines with rounded training bins, worst-row misses (bins)',np.bincount(err.astype(int)).tolist())
    # independent legal peak bounds. Both linear and quadratic projections are linear forms.
    corners=np.array(list(product([-512,511],repeat=3)))
    quadratic=np.vstack((np.ones(3),ON,ON**2))
    q= (corners@np.linalg.inv(quadratic)) @ np.stack([np.ones(X.size),X.ravel(),X.ravel()**2])
    f=predict(corners)
    print('largest linear, quadratic bin magnitudes over box',np.abs(f).max(),np.abs(q).max())
    assert not valid(q) and not valid(f)
    # With the rate and residual gates passed each prediction stays in bounds.
    bound=512+.33*np.max(np.abs(X))/abs(DF)+2
    lagrange=np.linalg.inv(quadratic)@np.stack([np.ones(X.size),X.ravel(),X.ravel()**2])
    qbound=bound+2*np.abs(lagrange).sum(axis=0).max()
    print('strict upper bounds after gate, linear and quadratic bins',bound,qbound)
    assert qbound<2140
    # The primary gate is strict on score and each competitor.
    s=np.zeros((3,13));s[:,6]=10;assert not peak_gate(s)
    s[:,6]=11;assert peak_gate(s)
    s[1,9]=11;assert not peak_gate(s)
def compact(ml):
    j=json.loads((ml/'deliver'/'interim.json').read_text())
    k=np.rint((np.array(j['frequency'])-1926269531.25)/DF).astype(int)-70992297
    r=np.array(j['rates'])
    assert gate(k,r)
    z=np.array(list(product([-1,0,1],repeat=3)))+k
    ok=gate(z,r)
    print('compact peaks, perturbation fits',k.tolist(),int(ok.sum()),len(ok))
    for label,ix in SEQ.items():
        err=abs(np.rint(predict(z[ok]))-np.rint(predict(k)))
        print(label,'worst-row displacements',np.bincount(err[:,ix].max(axis=(1,2)).astype(int)).tolist())
    return k,r,z[ok]
if __name__=='__main__':
    controls(); compact(Path(sys.argv[1]))
