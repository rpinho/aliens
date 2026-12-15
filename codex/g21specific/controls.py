from fixed import *
from concurrent.futures import ProcessPoolExecutor
def worker(seed):
 r=np.random.default_rng(seed);k=np.arange(96);on=np.arange(6)%2==0
 totals=np.zeros(4,dtype=int)
 for _ in range(128):
  drift=r.uniform(-.9,.9);center=256+drift*k
  ch=np.rint(center).astype(int);noise=r.standard_normal((96,513))
  tone=5*np.exp(-.5*((np.arange(513)-center[:,None])/1.6)**2)
  for i,x in enumerate([tone,0,tone*np.repeat(on,16)[:,None],tone[k[:,None],(np.arange(513)+r.integers(0,513,(96,1)))%513]]):
   y=noise+x
   p=(np.argsort(np.argsort(y,axis=1),axis=1)+.5)/513
   if _==0:assert np.array_equal(p,ranks(y))
   totals[i]+=passgate(assess(p,on,ch,150))
 return totals
if __name__=='__main__':
 with ProcessPoolExecutor(4)as pool:t=np.sum(list(pool.map(worker,range(430,446))),0)
 print('2048 per class',t)
 assert t[0]>=1946 and max(t[1:])<=20
