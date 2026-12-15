import numpy as np
dt=17.986224128
df=-2.835503418452676
x=(np.arange(16)-7.5)*dt
rates=np.arange(-30,31)*.01
offsets=np.rint(rates[:,None]*x/df).astype(int)
def standard(y):
 mid=np.median(y,axis=-1,keepdims=True);z=y-mid
 return z/(1.4826022185*np.median(np.abs(z),axis=-1,keepdims=True))
def search(z,nblock=1,width=1):
 n=z.shape[-1];sz=1024*nblock;j=(n-sz)//2
 assert j>18
 if width==3:z=(z+np.roll(z,-1,-1)+np.roll(z,1,-1))/np.sqrt(3)
 best=np.full((len(z),nblock),-np.inf);bins=np.zeros_like(best);slope=bins.copy()
 for rate,offset in zip(rates,offsets):
  total=sum(z[:,r,j+d:j+d+sz]for r,d in enumerate(offset)).reshape(len(z),nblock,1024)/4
  arg=total.argmax(-1)
  val=np.take_along_axis(total,arg[...,None],axis=-1)[...,0]
  upd=val>best
  best[upd]=val[upd];bins[upd]=arg[upd]-512;slope[upd]=rate
 return best,bins,slope
def fit(t,f,r):
 tc=t-t.mean();m=(tc*f).sum(-1)/(tc**2).sum()
 pred=f.mean(-1,keepdims=True)+m[...,None]*tc
 err=np.max(abs(pred-f),axis=-1)
 return m,err,(err<2*abs(df))&(abs(r-m[...,None]).max(-1)<=.03)
shifts=np.r_[0,-np.arange(32,6049,4),np.arange(32,6049,4)]
def ap(z,offset,width=3,d=shifts):
 k=np.rint(offset/df).astype(int)+z.shape[-1]//2
 w=width//2
 assert k.min()+d.min()>=w and k.max()+d.max()<z.shape[-1]-w
 return sum(z[np.arange(len(z))[:,None,None],np.arange(16)[None,:,None],k[...,None]+d+j]for j in range(-w,w+1)).sum(1)
def scale(m):
 controls=m[...,1:];mid=np.median(controls,axis=-1)
 mad=np.median(abs(controls-mid[...,None]),axis=-1)
 return (m[...,0]-mid)/(1.4826022185*mad)
def stats(m):
 a=m.sum(0);score=float(scale(a));s=scale(m)
 k=int((a[1:]>=a[0]).sum());n=len(a)-1
 return score,k,n,int((score>4)and(k<=.005*n)and(3*(s>0).sum()>=2*len(s))),s
