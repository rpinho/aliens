from ridge import *
def simulate():
 direct();t,k,y=load()
 for seed in [448,953]:
  rng=np.random.default_rng(seed)
  n=2048
  ix=rng.integers(0,len(t)-1,n);dt=t[ix+1]-t[ix]
  v=rng.uniform(.08,.16,n)
  amp=rng.choice([.8,1.5,4.,12.],n)
  sigma=rng.choice([.65,1.,1.5],n)
  step0=rng.choice([0.,1.,2.,4.],n)
  stationary=rng.random(n)<.2
  v[stationary]=0
  mid=rng.uniform(-25,25,n)
  off=rng.integers(400,6550,n)*rng.choice([-1,1],n)
  def one(j):
   center=mid+j*(dt*v/DF+step0)
   ang=center[:,None,None]+v[:,None,None]*x[None,:,None]/DF
   raw=cuts(y,k,ix+j,off)
   raw+=amp[:,None,None]*np.exp(-.5*((V-ang)/sigma[:,None,None])**2)
   fit=ridge(raw,1.)
   return fit[:,0]-center,fit[:,1]-v,fit[:,2]
  a,b,p=one(0);c,d,q=one(1)
  diff=c-a+step0-dt*(b+d)/(2*DF)
  print('seed',seed,'N pairs',n)
  for level in [.8,1.5,4.,12.]:
   mask=(amp==level)
   ok=(abs(a)<=1)&(abs(c)<=1)
   print('amplitude',level,'n',mask.sum(),'recovered both centers',sum(ok&mask),'peak 10/50/90',np.round(np.percentile(np.minimum(p,q)[mask],[10,50,90]),3),'abs join error 50/90/95',np.round(np.percentile(abs(diff-step0)[mask],[50,90,95]),3))
   if level>=4:assert sum(ok&mask)>=.98*mask.sum()
  for strong in [True,False]:
   for jump in [0.,1.,2.,4.]:
    mask=((amp>=4)==strong)&(step0==jump)
    print('strong',strong,'step',jump,'N',mask.sum(),'abs mismatch >2',sum(mask&(abs(diff)>2)))
  mask=stationary&(amp>=4)
  print('stationary, strong',mask.sum(),'falsely large slopes',sum(mask&(abs(b)>.04)))
  jj=np.flatnonzero(amp>=4)
  ii=rng.permutation(jj)
  resid=mid[jj]+dt[jj]*v[jj]/DF+c[jj]-(mid[ii]+a[ii])-dt[jj]*(v[ii]+b[ii]+v[jj]+d[jj])/(2*DF)
  print('random strong pairings excluding fixed points and steps, within two bins',sum((abs(resid)<=2)&(ii!=jj)),'of',sum(ii!=jj))
if __name__=='__main__':simulate()
