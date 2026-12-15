from pathlib import Path
import numpy as np,json
def normalize(x):
 db=10*np.log10(x.astype(float))
 mid=np.median(db,axis=-1,keepdims=True)
 sigma=1.4826*np.median(abs(db-mid),axis=-1,keepdims=True)
 assert np.all(sigma>0)
 return (db-mid)/sigma
def box(a):
 a=np.clip(a,-5,5)
 return sum(a[...,i:i+a.shape[-1]-4] for i in range(5))/5
def grids(t):
 u=(t-t[0,0])/(t[-1,-1]-t[0,0])
 shift=np.arange(-80,81,2)
 peaks=np.arange(-54,55,2)
 J=np.rint(shift[:,None,None,None]*u[None,None]).astype(int)+peaks[None,:,None,None]
 return J.reshape(-1,6,16),shift,peaks
def search(a,g):
 # n,6,16,289
 b=box(a)
 J,shift,peaks=g
 center=b.shape[-1]//2
 assert J.max()<center and J.min()>-center
 s=np.zeros((len(a),len(J)))
 for i in range(0,6,2):
  for j in range(16):s+=b[:,i,j,center+J[:,i,j]]
 best=s.argmax(axis=1)
 K=J[best]
 per=np.take_along_axis(b,(center+K)[...,None],axis=3)[...,0].mean(axis=-1)
 assert np.allclose(per[:,::2].mean(1),s.max(1)/48)
 i,j=np.unravel_index(best,(len(shift),len(peaks)))
 ok=(per[:,::2].mean(1)>.65)&(per[:,1::2].mean(1)>.65)&(per[:,1::2].min(1)>.35)
 return ok,per,peaks[j],shift[i],K
def test():
 t=340*np.arange(6)[:,None]+np.arange(16)*18.253611008
 g=grids(t)
 u=t/t.max()
 rng=np.random.default_rng(4908)
 counts=np.zeros(4,int)
 for n in range(64):
  x=rng.normal(size=(32,6,16,289))
  f=rng.uniform(-53,53,(32,1,1))+u*rng.uniform(-79,79,(32,1,1))
  inj=3*np.exp(-.5*((np.arange(-144,145)-f[...,None])/2)**2)
  pos=x+inj
  off=pos.copy();off[:,1::2]=x[:,1::2]
  scrambled=rng.permuted(pos,axis=3)
  for k,a in enumerate((pos,x,off,scrambled)):counts[k]+=int(search(a,g)[0].sum())
 print('continuity over 2048 each, all scans, noise, ON only, shuffled',counts)
 assert counts[0]>=1946 and counts[1:].max()<=20
 return counts.tolist()
if __name__=='__main__':test()
