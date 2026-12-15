from rates import *
from scipy.spatial import ConvexHull
def clip(a,v,b):
 left=a@v-b;inside=left<=0
 if inside.all():return a
 other=np.roll(a,-1,axis=0)
 r=np.roll(left,-1)
 change=inside!=np.roll(inside,-1)
 if not change.any():return np.empty((0,2))
 x=left[change]/(left[change]-r[change])
 cut=a[change]+x[:,None]*(other[change]-a[change])
 return np.vstack([a[inside],cut])
def feasible(x,w,f,temperature,R,L):
 y=np.log(f)-np.log(bb(w,temperature))
 k=ext(w.ravel())[np.where(rv==R)[0][0]].reshape(len(x),2)
 corner=np.array([[-1,1],[1,1],[1,-1],[-1,-1]])
 initial=np.array([[0,0],[30,0],[30,3],[0,3]],float)
 a=initial;seq=[];eps=np.log(1.25)
 assert (y-eps).min()>0 and (y+k*3+eps).max()<30
 for i in range(len(x)):
  if i:
   a=(a[:,None,:]+corner[None,:,:]*(x[i]-x[i-1])*L).reshape(-1,2)
  # clip points whose hull is ordered, recomputing hull after each cut
  for v,b in [(np.array([0,1]),3),(np.array([0,-1]),0)]+[(sign*np.array([1,-k[i,j]]),sign*y[i,j]+eps) for j in [0,1]for sign in [1,-1]]:
   if len(a)<3:return None
   a=clip(a[ConvexHull(a).vertices],v,b)
  if len(a)<3:return None
  seq.append(a[ConvexHull(a).vertices])
 witness=[np.mean(seq[-1],axis=0)]
 for i in range(len(x)-2,-1,-1):
  a=seq[i];z=witness[0];rad=L*(x[i+1]-x[i])+1.e-10
  for v in np.array([[1,0],[-1,0],[0,1],[0,-1]]):
   a=clip(a[ConvexHull(a).vertices],v,v@z+rad)
  witness.insert(0,np.mean(a,axis=0))
 a=np.stack(witness)
 assert np.max(abs(a[:,0,None]-k*a[:,1,None]-y))<eps+1e-7
 assert np.max(abs(np.diff(a,axis=0))/np.diff(x)[:,None])<=L+1e-7
 return a
def main():
 x,w,f,_=samples(inputs(True)[ID])
 q=read('joint.csv')[0];l=float(q['joint'])
 args=(x,w,f,float(q['temp']),float(q['rv']))
 assert feasible(*args,l-1e-5)is None
 a=feasible(*args,l+1e-5)
 write('path.csv',[dict(mjd=tm,lnscale=row[0],ebv=row[1])for tm,row in zip(x,a)])
if __name__=='__main__':main()
