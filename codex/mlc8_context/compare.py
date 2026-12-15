import numpy as np,sys
x=(np.arange(16)-7.5)*17.986224128
df=-2.835503418452676
d=np.r_[0,-np.arange(32,4001,4),np.arange(32,4001,4)]
def norm(y):
    z=y-np.median(y,axis=-1,keepdims=True)
    return z/(np.median(abs(z),axis=-1,keepdims=True)*1.4826022185)
def aperture(z,sh):
    k=z.shape[-1]//2+sh
    return sum(z[...,k+j]for j in [-1,0,1]).sum(axis=-2)
def score(v):
    delta=v-np.median(v[...,1:],axis=-1,keepdims=True)
    mad=np.median(abs(delta[...,1:]),axis=-1)
    return delta[...,0]/(1.4826022185*mad), (v[...,1:]>=v[...,:1]).sum(axis=-1)
def controls():
    rng=np.random.default_rng(2849)
    counts=np.zeros(4,int)
    for _ in range(32):
        z=rng.normal(size=(64,16,1024))
        inj=z.copy();inj[:,:,512]+=3
        mixed=z.copy();mixed[np.arange(64)[:,None],np.arange(16),rng.integers(0,1024,size=(64,16))]+=3
        wrong=z.copy();wrong[:,:,535]+=3
        for i,u in enumerate((inj,mixed,wrong,z)):
            s,g=score(aperture(norm(u),d[abs(d)<480]))
            counts[i]+=int(np.sum((s>4)&(g==0)))
    print('2048 planted mixed wrong noise',counts)
    assert counts[0]>1945 and max(counts[1:])<21
def peaks(z):
    best=np.full(len(z),-np.inf);k=np.zeros(len(z),int);rate=np.zeros(len(z))
    for r in np.arange(-30,31)/100:
        off=np.rint(x*r/df).astype(int)
        v=sum(z[:,j,3584+b:4608+b]for j,b in enumerate(off))/4
        sel=v.max(axis=1)>best
        k[sel]=v[sel].argmax(axis=1)-512;rate[sel]=r;best[sel]=v[sel].max(axis=1)
    return best,k,rate
if __name__=='__main__':
    controls()
    if '--controls' in sys.argv:sys.exit(0)
    z=norm(np.load('spectra.npy',allow_pickle=False).astype(float))
    for j,label in enumerate(('nominal1725','MLc8-anchor')):
        v=aperture(z[:,j],d)
        s,g=score(v)
        m,k,r=peaks(z[:,j])
        print(label,'scan static-score ge strongest anchor rate')
        for i in range(12):print(i+27,round(float(s[i]),3),int(g[i]),round(float(m[i]),3),int(k[i]),float(r[i]))
        for name,idx in [('early',slice(0,6)),('on',slice(6,12,2)),('off',slice(7,12,2))]:
            a,b=score(v[idx].sum(axis=0))
            print(name,round(float(a),4),int(b),len(d)-1,bool(a>4 and b==0))
