from prep import *
from scipy.optimize import differential_evolution,minimize
def run():
 t,d,p,w0,a,f=spectra()
 X=[q for q in read('inputs/summer.csv')if q['detector']=='3']
 t=np.r_[t,[float(q['mjd'])for q in X]]
 times,I,count=np.unique(t,return_inverse=True,return_counts=True)
 assert max(count)==2 and sum(count==2)==64 and min(np.diff(times))*86400>1
 w,l,h,x,r,o=obs()
 S,D,k=terms(x,r,555.)
 raw=np.array([float(z['raw_zp'])for z in o])
 ref=read('inputs/thermal.csv')[0]
 ii=np.where(count==2)[0]
 v=np.array([np.where(I==j)[0] for j in ii])+2
 mask=r>0
 star=S[mask];wav=x[mask];ext=k[mask];j=np.where(mask)[0];wt=r[mask]
 def models(point):
  E,s,M,Y,Z=point
  T=float(ref['grain_K'])*(s/A)**.25*(float(ref['M'])/M)**(1/6)
  screen=np.exp(-ext*E)
  base=np.bincount(j,weights=star*screen*s)
  dust=np.bincount(j,weights=bb(wav,T)*wt*screen/bb(5000/T,T))
  return T,base,dust
 def residual(point):
  T,b,d=models(point)
  e,s,m,Y,Z=point
  if Z==0:Z=Y
  q=np.r_[np.abs(ztf(o,b[:2])-raw)-.1,(l[2:]-b[2:]-Z*d[2:])/l[2:],(b[2:]+Y*d[2:]-h[2:])/h[2:]]
  for u,z in [v.T,v.T[::-1]]:
   # Amplitude lower bound at u cannot exceed upper at z.
   q=np.r_[q,((l[u]-b[u])*d[z]-(h[z]-b[z])*d[u])/(d[z]*l[u]+d[u]*h[z])]
  return q
 def fit(mlo,mhi):
  bounds=[(0,.35),(20,40),(mlo,mhi),(.01,150),(.01,200)]
  f=lambda z:max(max(residual(z)),(z[3]-z[4])/100)
  p=differential_evolution(f,bounds,tol=.0001,maxiter=50,seed=44,popsize=6,polish=False)
  sol=minimize(lambda z:np.log(z[-1]/z[-2]),p.x,method='SLSQP',constraints={'type':'ineq','fun':lambda z:np.r_[-residual(z)+1.e-10,z[-1]-z[-2]]},bounds=bounds,options={'ftol':1.e-10})
  print(mlo,p.fun,p.x,sol.success,sol.x,sol.fun,max(residual(sol.x)))
  if p.fun>=0:return
  z=sol.x*.997+p.x*.003 if sol.success else p.x
  if f(z)>0:z=p.x
  T,b,d=models(z)
  lo=np.full(len(times),z[3]);hi=np.full(len(times),z[4])
  np.maximum.at(lo,I,(l[2:]-b[2:])/d[2:])
  np.minimum.at(hi,I,(h[2:]-b[2:])/d[2:])
  assert np.all(hi>=lo)
  y=(hi+lo)*.5
  ff=b[2:]+d[2:]*y[I]
  worst=max(max(ff/h[2:]),max(l[2:]/ff))*1.25
  mag=abs(ztf(o,b[:2])-raw)
  assert worst<1.250001 and max(mag)<.1
  print('witness',T,worst,mag,y.max()/y.min())
  label=f'M{mlo}'
  save('amplitude'+label+'.csv',[dict(mjd=f'{tj:.9f}',count=ci,lower=ll,upper=hh,Y=yy)for tj,ci,ll,hh,yy in zip(times,count,lo,hi,y)])
  return dict(label=label,T=T,E=z[0],s=z[1],M=z[2],smallest=min(y),largest=max(y),factor=y.max()/y.min(),worst=worst,mag=max(mag))
 out=[]
 for u,vv in [(.6,1.),(.7852,.7852),(1.,1.)]:
  q=fit(u,vv)
  if q:out.append(q)
 if out:save('variable.csv',out)
if __name__=='__main__':run()
