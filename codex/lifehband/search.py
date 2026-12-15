from prep import *
from scipy.optimize import linprog,differential_evolution,minimize
def find(kind,T):
 w,l,h,x,r,o=obs(kind)
 S,D,k=terms(x,r,T)
 obs0=np.array([float(q['raw_zp'])for q in o])
 W=np.repeat(np.arange(len(w)),x.shape[1]).reshape(x.shape)
 sel=r>0
 k=k[sel];Z=W[sel];s=S[sel];d=D[sel]
 def f(a):
  e,u,v=a
  y=np.bincount(Z,weights=np.exp(-k*e)*(s*u+d*v))
  g=ztf(o,y[:2])-obs0
  return y,g
 def residual(a):
  y,g=f(a)
  return np.r_[np.log(y[2:]/h[2:]),np.log(l[2:]/y[2:]),(abs(g)-.10)*2.23]
 def score(a):return residual(a).max()
 bounds=[(0,.35),(5.,60.),(0.,100.)]
 q=differential_evolution(score,bounds,seed=88,popsize=5,tol=1.e-4,maxiter=50,polish=False)
 q1=minimize(lambda v:v[-1],np.r_[q.x,q.fun+.0001],method='SLSQP',constraints={'type':'ineq','fun':lambda v:v[-1]-residual(v[:-1])},bounds=bounds+[(-1,1)],options={'ftol':1.e-10})
 a=q1.x[:-1]if score(q1.x[:-1])<q.fun else q.x
 y,g=f(a)
 margin=max(np.max(l[2:]/y[2:]),np.max(y[2:]/h[2:]))*1.25
 return dict(kind=kind,T=T,e=a[0],stellar=a[1],cool=a[2],phot_g=g[0],phot_r=g[1],maxfactor=margin,passes=int(max(abs(g))<=.1 and margin<=1.25))
if __name__=='__main__':
 rows=[]
 for kind in ['Cent','Allpix','mono']:
  for temp in [483.34,581.,630.,650.,660.,670.,684.,822.,1150.]:
   q=find(kind,temp);rows.append(q);print(kind,temp,q['passes'],q['e'],q['maxfactor'],q['phot_g'])
 save('search.csv',rows)
