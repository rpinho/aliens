from season import *
from scipy.spatial import ConvexHull
box=np.array([[0,0],[30,0],[30,3],[0,3]],float)
corners=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])
def clip(p,a,b):
 left=p@a-b
 if (left<=0).all():return p
 if (left>0).all():return None
 new=[]
 for j,x in enumerate(left):
  if (x>0)!=(left[j-1]>0):
   new.append(p[j]+(p[j-1]-p[j])*(x/(x-left[j-1])))
  if x<=0:new.append(p[j])
 return np.array(new)
def propagate(p,dt):
 q=(p[:,None,:]+.25*abs(dt)*corners).reshape(-1,2)
 return q[ConvexHull(q).vertices]
def sweep(y,k,x,fac,ix):
 p=box
 for n,j in enumerate(ix):
  if n:p=propagate(p,x[j]-x[ix[n-1]])
  for w,b in [([0,-1],0),([0,1],3)]+[([sg,-sg*k[j,v]],sg*y[j,v]+np.log(fac))for v in [0,1]for sg in [-1,1]]:
   p=clip(p,np.array(w),b)
   if p is None:return None
 return propagate(p,x[ix[-1]]-tm)if len(ix)else box
def project(x,w,f,t,r,fac):
 y=np.log(f/bb(w,temps[t]));k=ext(w.ravel())[r].reshape(w.shape)
 assert (y-np.log(fac)).min()>0 and (y+3*k+np.log(fac)).max()<30
 l=sweep(y,k,x,fac,np.where(x<tm)[0])
 if l is None:return None
 h=sweep(y,k,x,fac,np.where(x>tm)[0][::-1])
 if h is None:return None
 p=box
 for poly in [l,h]:
  for a,b,d in ConvexHull(poly).equations:
   p=clip(p,np.array([a,b]),-d)
   if p is None:return None
 return p
def range_mag(p,t,r,c):
 optic,error=curve(c);z=optic[t,r]
 # Each edge gives a family of attainable values. Evaluate the vertices
 # and every crossing of an extinction grid node; interpolation error bounded.
 vals=[]
 for u,v in zip(p,np.roll(p,1,axis=0)):
  if abs(u[1]-v[1])<1e-10:es=np.array([u[1],v[1]]);s=np.array([u[0],v[0]])
  else:
   a,b=sorted([u[1],v[1]])
   es=np.r_[a,b,grid[(grid>a)&(grid<b)]]
   s=u[0]+(v[0]-u[0])*(es-u[1])/(v[1]-u[1])
  vals.extend(np.interp(es,grid,z)-K*s)
 return min(vals),max(vals),error[r]+1e-7
def study(meth):
 out=[]
 for label,x,w,f in cases(meth):
  if label!='summer26':continue
  for fac in [1.25,1.30]:
   for mode in ['full','old','dropcluster','dropnew']:
    new=np.array([float(r['mjd'])for r in read('candidate.csv')if r['detector']=='3'])
    keep={'full':x>0,'old':np.min(abs(x[:,None]-new),axis=1)>.00001,'dropcluster':abs(x-61260.79611)>.01,'dropnew':abs(x-61260.79611)>.00001}[mode]
    X=x[keep];W=w[keep];F=f[keep]
    T,R,_=bounds(W,F,fac)
    polys=[(project(X,W,F,t,r,fac),t,r)for t,r in zip(T,R)]
    for c in [co,0.]:
     ranges=np.array([range_mag(p,t,r,c)for p,t,r in polys if p is not None])
     a,b,e=ranges.T
     out.append(dict(method=meth,fac=fac,mode=mode,c=c,n=len(X),feasible_ir=len(ranges),brightest=np.min(a-e),mismatch=np.min(np.maximum(a-observed,observed-b)-e),ok10=np.sum((a+e<=observed+.1)&(b-e>=observed-.1)),ok25=np.sum((a+e<=observed+.25)&(b-e>=observed-.25))))
    print(out[-2],flush=True)
 return out
if __name__=='__main__':
 import multiprocessing
 with multiprocessing.Pool(2)as pool:ans=pool.map(study,['aperture','epsf'])
 z=ans[0]+ans[1]
 for item in z:
  if item['mode']!='full':continue
  for q in read('models.csv'):
   if q['sample']=='summer26'and q['method']==item['method'] and float(q['fac'])==item['fac']and float(q['c'])==item['c']:
    tol=float(q['tol']);good=item['ok10'if tol==.1 else 'ok25']>0
    assert (q['result']=='yes')==good and (good or item['mismatch']>tol)
 write('projection.csv',z)
