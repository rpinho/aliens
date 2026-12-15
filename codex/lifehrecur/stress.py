from assess import *
def weights(a,b,method,slope,center):
 q,z=grid(b,center)
 x=np.log(a[:,0]);edges=q.clip(x.min(),x.max())
 if method=='linear':
  U=np.stack([np.interp(edges,x,v)for v in np.eye(len(x))],axis=1)
 else:
  U=np.column_stack([np.ones(len(q)),edges,edges**2])@np.linalg.pinv(np.column_stack([np.ones(len(x)),x,x**2]))
 return U,np.exp((q-edges)*slope)*z
def simulate(a,b,seed):
 # Independent static blackbody spectra, powers with curvature and randomized slopes.
 rng=np.random.default_rng(seed);n=8192
 t=rng.uniform(700,7000,size=n);gamma=rng.uniform(-3,2,size=n)
 d=rng.uniform(-.8,.8,size=n)
 def spectra(x):
  j=x[None,:]
  y=j/np.sqrt(np.prod(windows[b][-2:]))
  r=14387.76877/t[:,None]
  return np.vstack([-3*np.log(j)-np.log(np.expm1(r/j)),gamma[:,None]*np.log(y)+d[:,None]*np.log(y)**2])
 def evaluate(part):
  return spectra(part[:,0])
 Q=np.vstack([np.log(x[:,1:3]) for x in a[:2]])
 full=[]
 for side in a[:2]:
  W,F=weights(side,b,'quad',0,1)
  m=np.exp(np.log(side[:,1:3]).T@W.T)@F
  assert np.allclose(m,integrate(side,b,'quad',0,1),rtol=1e-9)
  full.append(np.exp(evaluate(side)@W.T)@F)
 ratio=full[0]/full[1]
 perm=[]
 for side in a[:2]:
  W,F=weights(side,b,'quad',0,1)
  y=evaluate(side)
  y=np.take_along_axis(y,rng.random(y.shape).argsort(1),axis=1)
  perm.append(np.exp(y@W.T)@F)
 shuffled=perm[0]/perm[1]
 return ratio,shuffled
def stress(F):
 out=[];rng=np.random.default_rng(40061)
 for b in bands:
  T=tables(F,b)
  if len(T)<3:continue
  ids=sorted(T);I=ids[len(ids)//2]
  a=periods(F[b,I],b)
  r,p=simulate(a,b,seed=b)
  X=np.stack([T[k]['quad',0,1]for k in ids]);n=len(X);K=16384
  i=rng.integers(n,size=K);j=(i+rng.integers(1,n,size=K))%n
  U=X[i]/np.median(X,axis=0)
  V=np.where((rng.random(K)>.5)[:,None],U,1/U)
  S=np.column_stack([U[:,0],X[j,1]/np.median(X[:,1])])
  out.append(dict(b=b,source=I,n=len(r),max_deviation=np.max(abs(r-1)),q99deviation=np.quantile(abs(r-1),.99),shufq99=np.quantile(abs(p-1),.99),shuf_true=classify(b,V).mean(),shuf_mode=classify(b,S).mean(),reverse=classify(b,1/U).mean()))
 save('adversary',out)
if __name__=='__main__':stress(source('field'))
