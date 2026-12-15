import numpy as np, json, hashlib, csv, itertools, sys
from pathlib import Path
seconds=np.array([6379,6729,7078,7425,7772,8116,8647,9397,10165,10898,11264,11629,12010,12389,12765])
ts=17.986224128
times=(seconds-8647+8*ts)/1000
later=times[9:,None]+(np.arange(16)-7.5)*ts/1000
y=np.array([101,85,68,51,35,19,-7,-46,-84])
def predict(t,b,d,x):
 a=np.vander(t,d+1)
 co=np.linalg.lstsq(a,b,rcond=None)[0]
 check=np.linalg.solve(a.T@a,a.T@b)
 assert np.allclose(co,check,rtol=0,atol=1e-9)
 return np.polyval(co,x),co
def forecasts():
 out={}
 for name,lo,d in [('joint2',0,2),('joint1',0,1),('target1',6,1)]:
  t=times[lo:9];b=y[lo:];fit,co=predict(t,b,d,t)
  loo=np.array([predict(np.delete(t,i),np.delete(b,i),d,t[i])[0]-b[i] for i in range(len(b))]);k=predict(t,b,d,later)[0]
  passed=bool(max(abs(loo))<3 and max(abs(fit-b))<2)
  print(name,'fit max, loo max, gate',round(max(abs(fit-b)),5),round(max(abs(loo)),5),passed,'coeff',co,'predictions',np.round(k.mean(1),3))
  out[name]=dict(coeff=co.tolist(),gate=passed,loo=loo.tolist(),resid=(fit-b).tolist(),channels=np.rint(k).astype(int).tolist())
 return out
def synth():
 rng=np.random.default_rng(5773);n=2048;v=rng.uniform(-57,-42,n);b=rng.uniform(-20,10,n);a=rng.uniform(-2,2,n)
 vals=np.polyval # Evaluate exact trajectories and verify known injected parameters.
 coeff=np.linalg.lstsq(np.vander(times[:9],3),a*times[:9,None]**2+v*times[:9,None]+b,rcond=None)[0]
 assert np.max(abs(coeff-np.array([a,v,b])))<1e-9
 idx=rng.permutation(n);assert np.sum(abs(coeff[0]-a[idx])<1e-8)<10
 k=np.rint(a[:,None,None]*later**2+v[:,None,None]*later+b[:,None,None]).astype(int)
 u=rng.normal(0,1,(n,6,16));shift=rng.integers(4,6001,(n,6,16));bad=k+rng.integers(1,700,(n,6,16))*rng.choice([-1,1],size=k.shape)
 swapped=k[:,::-1];scramble=np.take_along_axis(k,rng.random(k.shape).argsort(axis=-1),axis=-1)
 def count(z):return int(((np.sum(z>0,(1,2))>=64)&(np.sum(np.median(z,axis=2)>0,axis=1)>=5)).sum())
 results=[count(u+3*(abs(q-k)<=1)) for q in [k,bad,swapped,k+shift,scramble]]+[count(u)]
 print('row and scan threshold counts for planted, wrong, reversed, displaced, scrambled, noise',results)
 assert results[0]>=1946 and max(results[1:4]+results[5:])<21
if __name__=='__main__':
 synth();f=forecasts();Path('forecast.json').write_text(json.dumps(f,indent=1)+'\n')
