from solve import *
from match import *
a=np.loadtxt('cadence.csv',delimiter=',')
assert len(a)==98
t=a[:,2]-2458730.164;th=np.deg2rad(a[:,3]);s,c=np.sin(th),np.cos(th)
X=design(t,s,c,a[:,4])
A=np.stack([orbit(t,s,c,p)for p in P])
sig=float(stars('dr4')[main]['parallax_error'])/np.sqrt(np.linalg.inv(X.T@X)[4,4])
R=A[0]-X@np.linalg.lstsq(X,A[0],rcond=None)[0]
drop=np.argsort(np.linalg.norm(R,axis=1))[-7:]
rng=np.random.default_rng(6718)
N=8192
O=rng.uniform(0,2*np.pi,N)
vec=np.array([np.cos(O),np.sin(O)])
for removed in [False,True]:
 keep=np.ones(len(t),bool)
 if removed:keep[drop]=False
 print('visits',sum(keep))
 dt=t[keep]
 b=X[keep];h=A[:,keep,:]
 g=np.cumsum(np.r_[True,np.diff(dt)>.5])
 print('clusters',g.max())
 for extra in [0.,.030,.060]:
  C=np.eye(len(dt))*sig**2+extra**2*(g[:,None]==g[None,:])
  L=np.linalg.cholesky(C)
  B=np.linalg.solve(L,b)
  M=np.eye(len(dt))-B@np.linalg.pinv(B)
  Z=np.array([M@np.linalg.solve(L,u)for u in h])
  U=np.linalg.qr(Z)[0]
  def score(Y):
   return ((U.transpose(0,2,1).reshape(-1,len(dt))@Y).reshape(5,2,-1)**2).sum(axis=1)
  noise=rng.normal(size=(len(dt),N))
  sham=score(noise)
  threshold=np.quantile(sham[:,:4096].max(axis=0),.99,method='higher')
  assert np.allclose(M@M,M)
  assert np.allclose(score(B@rng.normal(size=(5,N))),0)
  print('extra uas',int(1000*extra),'false /4096',sum(sham[:,4096:].max(axis=0)>threshold))
  for amp in [.0341,.0504,.0667]:
   Y=noise[:,4096:]+amp*Z[0]@vec[:,4096:]
   scores=score(Y)
   for j in range(5):
    D=np.column_stack((B,np.linalg.solve(L,h[j])))
    res=Y[:,:16]-D@np.linalg.lstsq(D,Y[:,:16],rcond=None)[0]
    alt=((M@Y[:,:16])**2).sum(axis=0)-(res**2).sum(axis=0)
    assert np.max(abs(alt-scores[j,:16]))<1e-7
   assert (np.argmax(score(Z[0]@vec),axis=0)==0).all()
   print('amp',amp,'any, correct maximum above threshold, >=9 advantage',sum(scores.max(0)>threshold),sum((scores[0]>threshold)&(scores.argmax(0)==0)),sum((scores[0]>threshold)&(scores[0]-scores[1:].max(0)>=9)))
