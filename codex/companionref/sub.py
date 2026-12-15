import json, numpy as np, hashlib
from pathlib import Path
D=Path('../radiostability')
if not (D/'band.npz').exists(): D=Path('../../radiostability/src')
H=Path('../mlc8/headers.json')
if not H.exists():H=Path('../../../outputs/alien-life/mlc8/headers.json')
w=2.835503418452676;dt=17.986224128
tau=dt*(np.arange(16)-7.5);i,j=np.triu_indices(16,1)
def fit(y,valid):
    use=valid[:,j]&valid[:,i]
    slopes=np.where(use,(y[:,j]-y[:,i])/(tau[j]-tau[i]),np.nan)
    m=np.nanmedian(slopes,axis=1)
    a=np.nanmedian(np.where(valid,y-m[:,None]*tau,np.nan),axis=1)
    mu=np.sum(valid*y,axis=1)/valid.sum(1)
    tc=(tau*valid).sum(1)/valid.sum(1)
    ml=((y-mu[:,None])*tau*valid).sum(1)/(((tau-tc[:,None])**2*valid).sum(1))
    def res(m,a):
        e=np.where(valid,abs(y-m[:,None]*tau-a[:,None]),np.nan)
        return np.nanmedian(e,axis=1),np.nanmax(e,axis=1)
    return a,m,ml,*res(m,a),*res(ml,mu-ml*tc)
def peaks(z):
    y=(z[:,:,:-2]+z[:,:,1:-1]+z[:,:,2:])/np.sqrt(3)
    k=np.argmax(y,axis=2)
    mask=abs(k[:,:,None]-np.arange(y.shape[-1]))>5
    return k-64,y.max(2),np.where(mask,y,-np.inf).max(2),np.argmax(z,2)-65
def jumps(k,good):
    return ((abs(np.diff(k,axis=1))>4)&good[:,1:]&good[:,:-1]).sum(1)
rng=np.random.default_rng(7750)
for kind in ['noise','line','jump','second','scramble']:
 counts=np.zeros(5,int)
 for b in range(16):
    y=rng.normal(size=(256,16,131));rows=np.arange(16)
    pos=65+np.rint(rng.uniform(-.3,.3,(256,1))*tau/w).astype(int)
    if kind=='jump':pos[:,8:]+=16
    if kind=='scramble':pos=np.take_along_axis(pos,rng.random((256,16)).argsort(1),axis=1)
    if kind!='noise':y[np.arange(256)[:,None],rows,pos]+=32
    if kind=='second':y[np.arange(256)[:,None],rows,pos-30]+=20
    k,s,z,h=peaks(y)
    use=s>7
    ok=use.sum(1)>=10
    jmp=jumps(k,use)
    counts[:3]+=[ok.sum(),(jmp>0).sum(),((z>7).sum(1)>=8).sum()]
    if ok.any():
        a,m,ml,r,e,p,o=fit(k[ok],use[ok])
        counts[3:]+=[(r<=2).sum(),(e<=2).sum()]
 print(kind,counts)
 if kind=='line':assert counts[0]==4096 and counts[1]==0
 if kind=='jump':assert counts[1]==4096
 if kind=='second':assert counts[2]==4096
 if kind=='noise':assert counts[0]==0
x=np.load(D/'band.npz')['y'].astype(float)
ct=np.array([int(v.split()[1])for v in (D/'family.txt').read_text().splitlines()[:18]])
t=np.array([h['header']['tstart']for h in json.loads(H.read_text())])
t=(t-t[0])*86400
x-=np.median(x,axis=2,keepdims=True)
x/=1.4826*np.median(abs(x),axis=2,keepdims=True)
cut=np.stack([v[:,q-65:q+66] for q,v in zip(ct-647000,x)])
k,s,z,h=peaks(cut)
for g in [7,5,10]:
 valid=s>g
 ok=valid.sum(1)>=10
 p=ct[:,None]+k
 jj=jumps(k,valid)
 a,m,ml,r,e,u,o=fit(p[ok],valid[ok])
 print('threshold',g,'strong',valid.sum(),'single agreement',((abs(k-h)<=2)&valid).sum(),'secondary',((z>g)&valid).sum(),'jumps',sum(jj),'scans',sum(ok),'median and max fits',sum(r<=2),sum(e<=2),sum(u<=2),sum(o<=2))
 if g==7:
    for b in range(18):
        print('scan',27+b,valid[b].sum(),(z[b]>g).sum(),jj[b],np.where(valid[b],k[b],99))
    for b,idx in enumerate(np.flatnonzero(ok)):
        print('fit',27+idx,*np.round([a[b],-m[b]*w,-ml[b]*w,r[b],e[b],u[b],o[b]],3))
 if ok.sum()>=2:
    delta=np.diff(t[ok]);d=np.diff(a)
    def err(rate):return np.median(abs(d-rate*delta),axis=-1)
    score=err(m[:-1])
    perms=rng.random((4096,len(d))).argsort(1)
    tim=rng.random((4096,len(a))).argsort(1)
    print('next median errors in bins',np.round([score,err(-.14/w),err(0)],2),'rate and time nulls',sum(err(m[:-1][perms])<=score),sum(np.median(abs(np.diff(a[tim])-m[:-1]*delta),axis=-1)<=score))
valid=s>7
pair=valid[:,:-1]&valid[:,1:]
ix,lx=np.where(pair&(abs(np.diff(k,axis=1))>4))
print('adjacent',pair.sum(),'all jumps',len(ix))
for n,l in zip(ix,lx):
 print('jump',27+n,l+1,int(k[n,l+1]-k[n,l]),int(h[n,l+1]-h[n,l]),'power',s[n,l:l+2].round(2),'secondary',z[n,l:l+2].round(2))
print('one-channel jumps above four',jumps(h,valid).sum())
for case in ('smooth','switch'):
 stats=np.zeros(4,int)
 for b in range(16):
    y=rng.normal(size=(256,16,131));rows=np.arange(16)
    center=65+rng.uniform(-.5,.5,(256,1))-rng.uniform(.05,.36,(256,1))*tau/w
    xaxis=np.arange(131)[None,None,:]
    def inject(c,amp):
        y[:]+=amp*np.exp(-.5*((xaxis-c[:,:,None])/.78)**2)
    if case=='smooth':inject(center,30)
    else:
        sw=rng.integers(3,12,(256,1))
        amp=rows>=sw
        inject(center,np.where(amp,1,30)[:,:,None])
        inject(center-10,np.where(amp,30,1)[:,:,None])
    kk,ss,zz,hh=peaks(y);v=ss>7
    stats += [(v.sum(1)>=10).sum(),(jumps(kk,v)>0).sum(),(jumps(hh,v)>0).sum(),((zz>7)&v).any(1).sum()]
 print(case,stats)
 if case=='smooth':assert stats[1]==0
 else:assert stats[1]==stats[2]==4096
assert list(k[ix,lx+1]-k[ix,lx])==[-12,-9,-6,-13,-11,-10,-12]
assert list(h[ix,lx+1]-h[ix,lx])==[-1,-8,-6,-13,-11,-10,-11]
