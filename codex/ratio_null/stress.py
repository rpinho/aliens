from run import *
t,x,y=read();f=t/t[-1];g=4*f*(1-f)
m=[((z-z[-1]*f)*g).sum()/np.dot(g,g)for z in [x,y]]
print('quadratic fits',[round(float(v),6)for v in m])
assert np.allclose(m,[-1.36,-2.26],atol=.005)
d=need(x,y,5,2);n=32768
for i,(lo,hi)in enumerate([(.025,.2),(.04,.16)]):
 rng=np.random.default_rng(4852+i)
 rates=np.sort(np.exp(rng.uniform(np.log(lo),np.log(hi),(2*n,2))),axis=1)
 end=rates[rates[:,1]<=rates[:,0]*4][:n].T[:,:,None]*t[-1]/2.835503418452676
 ideal=rng.uniform(-.5,.5,(2,n,1))+end*f
 bend=np.array([1.36,2.26])[:,None,None]*rng.standard_normal((2,n,1))*g
 for tag,z in [('independent',bend),('same',-abs(bend))]:
  X,Y=np.rint(ideal+z).astype(int)
  c=calc(X,Y)
  anyhit=np.zeros(n,bool)
  for a,b in ratios(10):
   A=Y*b-X*a
   lo_bound=np.max(A*7-3*(a+b),axis=1)
   hi_bound=np.min(A*7+3*(a+b),axis=1)
   anyhit|=lo_bound<=hi_bound
  assert np.array_equal(anyhit,c[10][:,0]<=d)
  print(lo,hi,tag,(c[0][:,0]<=d).sum(),anyhit.sum(),anyhit.mean())
