from model import *
def vectorized(y,chunk=32):
 a=design()/sc[None,:,None];proj=np.linalg.pinv(a)
 best=[];allowed=[]
 for i in range(0,len(y),chunk):
  p=proj@(y[i:i+chunk]/sc).T
  err=a@p-(y[i:i+chunk]/sc).T
  chi=(err*err).sum(1)
  best.extend(chi.argmin(0));allowed.extend((abs(err)<=2).all(1).any(0))
 return np.array(best),np.array(allowed)
def run():
 rng=np.random.default_rng(1727)
 a=design();i=rng.integers(0,len(period),4096)
 p=rng.normal(size=(len(i),3))*[0,55,55];p[:,0]=-790
 y=np.einsum('nij,nj->ni',a[i],p)
 for label,dat in [('exact',y),('noisy',y+sc*rng.uniform(-.5,.5,y.shape)),('shuffled',np.c_[rng.permuted(y[:,:3],axis=1),rng.permuted(y[:,3:],axis=1)])]:
  best,allowed=vectorized(dat)
  print(label,'accepted',sum(allowed),'period within 10%',sum(abs(period[best]/period[i]-1)<.10))
  if label=='exact':assert np.all(allowed) and np.max(abs(period[best]/period[i]-1))<.01
 y=np.r_[hs,dr]+sc*rng.uniform(-.5,.5,(4096,6))
 for frame,off in [('local',0),('stellar',np.r_[bary(tr),(bary(tr+1)-bary(tr-1))/2])]:
  best,allowed=vectorized(y-off)
  print(frame,'perturbation fits',sum(allowed),'period quantiles',np.percentile(period[best],[1,50,99]).round(3))
 # Forecast envelope at actual midpoint times, no re-estimation
 import re,json
 from pathlib import Path
 a=json.loads(Path('catalog.json').read_text())['data']
 times=np.array([int(re.search('guppi_57514_([0-9]+)',next(r['url']for r in a if r['id']==i))[1])-40640 for i in [*range(70363,70379,3),*range(70399,70415,3)]])
 p,e,b,ok=estimate(design(),np.r_[hs,dr])
 vals=np.einsum('nij,nj->ni',basis(times,2*np.pi/period[ok]),p[ok])
 print('envelope width Hz',np.ptp(vals,axis=0).round(4))
if __name__=='__main__':run()
