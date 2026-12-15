from shared import *
from concurrent.futures import ThreadPoolExecutor
def static(seed):
 rng=np.random.default_rng(seed);n=8192;sigma=.01
 m=np.sort(rng.uniform(-.02,.02,(3,n)),axis=0)
 p=rng.uniform(-.03,.03,(7,n));w=rng.uniform(.1,1,(7,n))
 y=(np.exp(-.5*((m[:,None,:]-p)/sigma)**2)*w).sum(1)
 assert np.max(bound([*m,*y],sigma))<1e-10
 sat=np.exp(-.5*((m-p[0])/sigma)**2)
 assert abs(bound([*m,*sat],sigma)).max()<1e-10
 y[1]*=1.25
 assert (bound([*m,*y],sigma)>0).sum()==4177 # underpowered; excluded
 y[1]=sat[1]*1.25
 assert (bound([*m,sat[0],y[1],sat[2]],sigma)>np.log(1.24)).all()
 shuf=(bound([*m,sat[0],rng.permutation(sat[1]),sat[2]],sigma)>0).sum()
 print('bound',seed,n,shuf)
def line(seed):
 rng=np.random.default_rng(seed);n=8192
 b=rng.uniform(.7,1.3,(n,3))
 k=rng.uniform(.001,1,(n,3));amp=rng.uniform(1,9,n)
 y=b+k*amp[:,None];lo,hi=fit1(k,b,y,1.000001)
 assert np.all((lo<=amp)&(amp<=hi))
 false=y.copy();false[:,0]*=.5
 l,h=fit1(k,b,false,1.001);assert (h<l).all()
 l,h=fit1(k,b,y[rng.permutation(n)],1.001)
 assert (h>=l).sum()<10
 try:fit1(k*0,b,y,1.30);assert False
 except ValueError:pass
 print('line',seed,n,(h>=l).sum())
def phot(seed):
 rng=np.random.default_rng(seed)
 S=seds([4500,800,250])
 K=np.array([integrate(k,S) for k in ['Ks','W2','W4']])
 n=8192
 x=np.exp(rng.uniform(-1,3,(3,n)));y=K@x
 assert abs(solve(K,y)/x-1).max()<1e-8
 # independently integrate Planck Flambda against photon responses
 for k in ['W1','W2','W3','W4','Ks','g','r']:
  w,r=band(k);b=integrate(k,S)
  F=S(w)/w**2
  assert np.allclose(b,((F*r*w**2)[:,:-1]+(F*r*w**2)[:,1:])@np.diff(w)/2)
  assert abs(integrate(k,lambda w:1)-1)<1e-12
 y0=np.array([integrate(k,S)for k in ['W1','W3']])@x
 idx=rng.permutation(n)
 shuf=(abs(np.log(y0[:,idx]/y0)).max(0)<.001).sum()
 assert shuf<10
 # Negative amplitudes must remain negative in unconstrained inversion
 x[1]*=-1
 assert np.all(solve(K,K@x)[1]<0)
 print('phot',seed,n,shuf)
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:
  list(pool.map(lambda f:f(9841),[line,phot,static]))
