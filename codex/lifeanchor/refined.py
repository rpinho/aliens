from donut import *
from scipy.ndimage import gaussian_filter
def radial(q,p=(667,2128)):
 y,x=np.mgrid[-110:111,-110:111]
 z=q[y+p[1],x+p[0]]
 r=np.rint(np.hypot(x,y)).astype(int)
 med=[np.median(z[r==v])for v in range(111)]
 return med
def conv(q,kernel):
 z=np.clip(q,0,700).reshape(800,3,800,3).mean((1,3))
 # 71^2 pixels for +-105
 kernel=kernel[:213,:213].reshape(71,3,71,3).mean((1,3))
 kernel/=np.linalg.norm(kernel)
 f=fftconvolve(z-gaussian_filter(z,6),kernel[::-1,::-1],mode='same')
 y,x=np.where((f==maximum_filter(f,11))&(f>0))
 keep=(y>37)&(x>37)&(y<763)&(x<763)
 y=y[keep];x=x[keep]
 order=np.argsort(-f[y,x]);x=x[order];y=y[order]
 def refit(a,b):
  c=f[y,x];l=f[y-b,x-a];r=f[y+b,x+a]
  return 1.5*(r-l)/np.maximum(2*c-l-r,1e-6)
 return np.column_stack([3*x+1+refit(1,0),3*y+1+refit(0,1),f[y,x]])
def fit(a,fold):
 G=(pos-pos[0])*scale
 O=(a[:360,:2]-1199)*np.array([-.74,.74])
 train=(sid.astype(np.int64)//128)%4!=fold;train[0]=False
 valid=~train;valid[0]=False
 A=np.column_stack([np.ones(len(G)),G])
 tree=cKDTree(O)
 best=0
 for theta in np.arange(-.035,.036,.005):
  z=np.array([[1.,theta],[-theta,1.]])
  Y=G@z
  g=Y[train&(mag<13.4)]
  delta=(O[:90,None,:]-g[None,:,:]).reshape(-1,2)
  p=np.rint(delta/8).astype(int)+45
  ix=(p.min(1)>=0)&(p.max(1)<91)
  C=np.bincount(p[ix,0]*91+p[ix,1],minlength=91**2).reshape((91,91))
  key=np.array(np.unravel_index(np.argmax(C),C.shape));shift=(key-45)*8
  s=C.max()
  if s>best:best=s;pred=Y+shift
 for rad in [12,9,6,4,3,2,1.5,1.5]:
  d,j=tree.query(pred);use=train&(d<rad)
  if use.sum()<4:break
  coef=np.linalg.lstsq(A[use],O[j[use]],rcond=None)[0]
  pred=A@coef
 d,j=tree.query(pred);use=train&(d<1.5)
 ctrl=cKDTree(O).query(pred+[19.,-33.])[0]
 stat=dict(nfit=int(use.sum()),fitmed=np.median(d[use]),ntest=int((valid&(d<1.5)).sum()),testmed=np.median(d[valid&(d<1.5)]),nshift=int(np.sum((ctrl<1.5)&valid)),dist=d[0])
 stat['accepted']=int(stat['nfit']>=35 and stat['ntest']>=15 and stat['fitmed']<.9)
 return stat,pred/[-.74,.74]+1199,d,j
def profile(q):
 x,y=corr(q,70)[0,:2].astype(int)
 z=np.clip(q[y-106:y+107,x-106:x+107],0,300)
 return z-gaussian_filter(z,15)
if __name__=='__main__':
 q=read(82174802)
 print(np.round(radial(q),0))
 for r in [82174802,82174605,81821102]:
  q=read(r);a=conv(q,profile(q))
  for p in [0,1]:
   z,g,d,j=fit(a,p)
   print(r,p,z,g[0]);print([sum(d[mag<v]<1.5)for v in [12,13,14,15,16]])
