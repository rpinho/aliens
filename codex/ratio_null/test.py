import numpy as np
from math import gcd
def ratios(k):
 return [(a,b)for a in range(1,k+1)for b in range(1,k+1)if gcd(a,b)==1 and b<=a<=4*b]
def need(x,y,a,b):
 # Avoid float tie errors.
 return np.ptp(y*b-x*a,axis=-1)/(2.*(a+b))
def controls():
 r=np.random.default_rng(1461);n=4096
 x=np.cumsum(r.uniform(4,14,size=(n,9)),axis=1)
 y=2.5*x+r.uniform(-3,3,size=(n,1))
 x,y=[np.rint(z).astype(int)for z in (x,y)]
 a=need(x,y,5,2);z=np.take_along_axis(y,r.random(y.shape).argsort(1),axis=1)
 null=sum(need(x,z,5,2)<=.5)
 assert a.max()<=.5 and null<41
 i,j=np.triu_indices(9,1)
 for p,q in ratios(20):
  brute=np.max(abs((y[:,i]-y[:,j])*q-(x[:,i]-x[:,j])*p),axis=1)/(2*(p+q))
  assert np.array_equal(brute,need(x,y,p,q))
 print('4096 planted, wrong-time acceptances',null,'independent ratio checks',n*len(ratios(20)))
if __name__=='__main__':controls()
