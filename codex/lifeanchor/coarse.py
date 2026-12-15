from common import *
def coarse(G,O,a,train):
 # Cross-correlate pair displacement vectors across arbitrary angles and both parities.
 g=G[np.argsort(np.where(train,mag,np.inf))[:28]]
 o=O[np.argsort(-a['flux'])[:80]]
 def vectors(x):
  i,j=np.triu_indices(len(x),1)
  z=x[:,0]+1j*x[:,1];v=z[j]-z[i]
  return v[abs(v)>120.]
 u=vectors(g);v=vectors(o)
 k=np.argsort(abs(v));v=v[k]
 slow,high=np.searchsorted(abs(v),[abs(u)*.975,abs(u)*1.025])
 i=np.repeat(np.arange(len(u)),high-slow);j=np.arange(len(i))+np.repeat(slow-np.cumsum(high-slow)+(high-slow),high-slow)
 best=0;T=None
 for parity in [1,-1]:
  r=v[j]/(u[i]if parity==1 else u[i].conj())
  ang=np.angle(r)%np.pi
  count=np.bincount(np.rint(ang*360/np.pi).astype(int)%360,minlength=360)
  a0=(count+np.roll(count,1)+np.roll(count,-1)).argmax()*np.pi/360
  sel=abs(np.sin(ang-a0))<.015
  for sign in [1,-1]:
   factor=sign*np.exp(1j*a0)*np.median(abs(r[sel]))
   z=np.array([[factor.real,factor.imag],[-parity*factor.imag,parity*factor.real]])
   d=(o[:,None,:]-(g@z)[None,:,:]).reshape(-1,2)
   p=np.rint(d/12).astype(int)+150
   ix=(p.min(1)>=0)&(p.max(1)<301)
   C=np.bincount(p[ix,0]*301+p[ix,1],minlength=301**2).reshape((301,301))
   key=np.array(np.unravel_index(np.argmax(C),C.shape))
   shift=(key-150)*12
   n=C.max()
   if n>best:best=n;T=z
 return T
