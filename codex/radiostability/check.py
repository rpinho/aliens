import numpy as np, hashlib,sys
from pathlib import Path
def score(x,w):
    if w==3:x=x+np.roll(x,1,-1)+np.roll(x,-1,-1)
    b=x.reshape(-1,2048)
    c=b-np.median(b,axis=-1,keepdims=True)
    return (c/(1.4826*np.median(abs(c),axis=-1,keepdims=True))).reshape(x.shape)
def test():
    rng=np.random.default_rng(91049)
    for w in (1,3):
        counts=np.zeros(3,int)
        for i in range(16):
            r=256; k=rng.integers(150,1900,r)
            shifts=rng.integers(-24,25,r)
            x=rng.normal(size=(r,2048))
            j=np.arange(r)
            def see(y,l):
                v=score(y,w)[j[:,None],l[:,None]+np.arange(-24,25)]
                return int(((v.max(1)>6)&(abs(v.argmax(1)-24-shifts)<=2)).sum())
            counts[0]+=see(x,k)
            x[j,k+shifts]+=20
            counts[1]+=see(x,k)
            counts[2]+=see(x,np.roll(k,1))
        print('width',w,'noise, recovered, shuffled',*counts)
        assert counts[1]>4090 and counts[0]<10 and counts[2]<50
def measure(x,w):
    z=score(x,w)
    n=z.shape[-1];freq=np.arange(n)
    use=(freq>=2048)&(freq<n-2048)&(abs(freq-n//2)>256)&(abs(freq-70992297%n)>16384)
    chosen=[]
    cand=np.where(use&(z[6]>=8))[0]
    for p in cand[np.argsort(-z[6,cand])]:
        if all(abs(p-q)>=64 for q in chosen):chosen.append(int(p))
    print('width',w,'available channels',use.sum(),'max',round(float(z[6,use].max()),2),'candidates',len(chosen))
    good=[]
    for p in chosen:
        v=z[:,p-24:p+25]
        s=v.max(1);d=v.argmax(1)-24
        ok=np.all(s[[8,10]]>=6)
        if ok:good.append((p,d[8],d[10]))
        if ok or p in chosen[:4]:
            print('channel',p,'on scores',s[[6,8,10]].round(2),'offsets',d[[6,8,10]],'recurrent',ok,'support',int((s>=6).sum()))
    print('surviving',len(good))
    for i,j in [(6,8),(6,10),(8,10)]:
        a,b=np.where(use,np.clip(z[[i,j]],-4,4),0)
        s=np.array([np.sum(a*np.roll(b,-k)) for k in range(-24,25)])
        print(i+27,j+27,'best lag',s.argmax()-24,'score per sqrt(N)',round(float(s.max()/np.sqrt(use.sum())),3),'zero',round(float(s[24]/np.sqrt(use.sum())),3),'minus 11',round(float(s[13]/np.sqrt(use.sum())),3))
    return z
test()
x=np.stack([np.load(f'local/{n}.npy') for n in range(27,45)])
for i,row in enumerate(x):assert hashlib.sha256(row.tobytes()).hexdigest()==Path('raw.txt').read_text().splitlines()[i].split()[1]
for w in [1,3]:z=measure(x,w)
dc=1033216*137//2
k=dc-67*1048576
assert k==520704 and k!=524288
assert abs(1926.26953125-2.835503418452676e-6*dc-1725.5859375)<1e-10
assert (np.argmax(x[:,k-24:k+25],axis=1)==24).all()
print('true DC',dc,k,'18/18')
for w in [1,3]:
    z=score(x,w)
    q=np.arange(1048576)
    use=(q>=2048)&(q<1048576-2048)&(abs(q-k)>256)&(abs(q-524288)>256)&(abs(q-70992297%1048576)>16384)
    assert use.sum()==1010685 and not use[k]
    for y in [z[6],z.sum(0)/np.sqrt(18)]:
        r=np.flatnonzero((y>=8)&use)
        print('width',w,'above',len(r),'top',round(float(y[use].max()),3),'top indices',r[np.argsort(-y[r])][:8])
    print('other candidate scans',np.flatnonzero(z[:,650126:650175].max(1)>=6)+27)
    for i,j in [(6,8),(6,10),(8,10)]:
        a,b=np.where(use,np.clip(z[[i,j]],-4,4),0)
        s=np.array([np.sum(a*np.roll(b,-k)) for k in range(-24,25)])
        print('corrected',i+27,j+27,'best lag',s.argmax()-24)
