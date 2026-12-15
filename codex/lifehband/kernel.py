from shared import *
lab=dict(np.load('inputs/lab.npz'))
def profile(k,center,kind='Cent',shift=0.,truncate=3.):
 ci=1 if kind=='Cent' else 3
 c=lab[f'center{k}'][:,ci]
 i=np.argmin(abs(c-center))
 bw=lab[f'center{k}'][i,ci+1]
 # Recenter and translate closest laboratory channel. Treat out-of-band scatter as uncertain.
 w,r=lab[f'{kind}{k}'][i].T
 v=np.argsort(w);w=w[v];r=r[v]
 assert (np.diff(w)>0).all()
 use=abs(w-c[i])<truncate*bw
 w=w[use]-c[i]+center+shift*bw
 r=np.maximum(0,r[use])
 return w,r,bw,i+1
def d6(kind='Cent',shifts=(0,0,0)):
 c=np.array([float(q['um'])for q in read('inputs/bw.csv') if q['d']=='6'])
 b=np.array([float(q['width'])for q in read('inputs/bw.csv') if q['d']=='6'])
 for mode in [kind]:
  out=[]
  for i in range(3):
   x0=c[i]
   if mode in ['gauss','lorentz','broad']:
    w=np.linspace(x0-.35,x0+.35,35001)
    x=(w-x0)/b[i]-shifts[i]
    r=1/(1+4*x*x) if mode=='lorentz' else np.exp(-4*np.log(2)*(x/(1.5 if mode=='broad' else 1.))**2)
   else:
    w,r,bw,n=profile(6,x0,mode,shifts[i],100)
    assert abs(bw/b[i]-1)<.1
   # continuum contribution in averaged Fnu units, line integral proportional to R(lambda)/lambda
   out.append((w,r/(w*np.trapezoid(r/w,w)*bb(x0,4500))))
  return out
def piecewise(curves,lower,upper,cap=None):
 # for all line wavelengths satisfying k_j>0 and all amplitudes.
 # On each piece h_j = k_j(lambda) affine. Need max lo_j / k_j <= min hi_i / k_i.
 # Equivalently for every i,j: lo_j*k_i <= hi_i*k_j, giving an affine test.
 knots=np.unique(np.concatenate([w for w,r in curves]))
 knots=knots[(knots>=max(w.min()for w,r in curves))&(knots<=min(w.max()for w,r in curves))]
 # kernels are linearly interpolated in normalized R(lambda)/lambda.
 response=np.stack([np.interp(knots,w,r) for w,r in curves])
 if cap is not None:
  response=np.vstack([response,np.ones_like(knots)])
  lower=np.r_[lower,0.];upper=np.r_[upper,cap]
 left=response[:,:-1];right=response[:,1:]
 A=(left[:,None,:]*lower[None,:,None]-left[None,:,:]*upper[:,None,None]).reshape(len(lower)**2,-1)
 Z=(right[:,None,:]*lower[None,:,None]-right[None,:,:]*upper[:,None,None]).reshape(len(lower)**2,-1)
 ok=((left+right)>0).all(0)
 # location t in [0,1] with (1-t)*A+t*Z<=0
 ok &= ~((A>0)&(Z>0)).any(0)
 cut=A/np.where(A==Z,1,A-Z)
 lb=np.where((A>0)&(Z<=0),cut,0.).max(0)
 ub=np.where((A<=0)&(Z>0),cut,1.).min(0)
 ok&=lb<=ub
 for j in np.where(ok)[0]:
  t=(lb[j]+ub[j])/2;k=(1-t)*left[:,j]+t*right[:,j]
  if k.min()<=0:continue
  low,high=(lower/k).max(),(upper/k).min()
  if low<=high+1.e-10*max(low,1.):return (1-t)*knots[j]+t*knots[j+1],(low+high)/2,k
 return None
def verify():
 bad=np.diff(lab['Cent4'][:,:,0],axis=1)<0
 assert bad.any()
 for k in [1,2,3,4,5,6]:
  for x in lab[f'center{k}'][:,1]:
   w,r,_,_=profile(k,x)
   assert np.min(np.diff(w))>0 and min(r)>=0 and max(r)>.9
 rng=np.random.default_rng(334)
 n=8192
 trials=0
 for i in range(n):
  curves=[(np.arange(4.),rng.uniform(.1,1.,4)) for _ in range(3)]
  a=rng.uniform(.01,10)
  x=rng.uniform(0.,3.)
  y=a*np.array([np.interp(x,w,r) for w,r in curves])
  q=piecewise(curves,y*.99999,y*1.00001)
  assert q is not None and np.max(abs(q[1]*q[2]/y-1))<.0000101
  assert piecewise(curves,y*.99999,y*1.00001,cap=.05*a) is None
  # construct impossible ratio
  z=y.copy();z[1]=100*y[0]
  assert piecewise(curves,z*.99,z*1.01) is None
  z=rng.permutation(y)
  trials+=int(piecewise(curves,z*.99999,z*1.00001) is not None and np.any(z!=y))
 assert trials<10
 print('random line controls',n,'nonidentity scrambled',trials)
if __name__=='__main__':verify()
