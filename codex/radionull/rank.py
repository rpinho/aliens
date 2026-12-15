import numpy as np
def beat(pop,values,matched=False):
 """Half ties. For an in-population or nonnegative additive trial remove the original cell."""
 x=pop.reshape(-1,pop.shape[-1]); v=values.reshape(len(x),-1)
 ans=np.empty(v.shape)
 for j,a in enumerate(x):
  a=np.sort(a)
  ans[j]=.5*(np.searchsorted(a,v[j],side='left')+np.searchsorted(a,v[j],side='right'))
 if matched:
  assert np.all(v>=x)
  ans-=np.where(v>x,1.,.5)
 return (ans/(pop.shape[-1]-int(matched))).reshape(values.shape)
def judge(q):
 val=q.mean(0)
 rank=len(val)-np.searchsorted(np.sort(val),val)
 return val,rank,((q>.5).sum(0)>=8)&(rank<=3)&(val>=.57)
def preflight():
 x=np.array([[1.,2.,2.,4.]])
 assert np.array_equal(beat(x,x,True),[[0,.5,.5,1.]])
 assert np.array_equal(beat(x,x+10,True),np.ones_like(x))
 for seed in [133,714]:
  rng=np.random.default_rng(seed)
  counts=np.zeros(3,int)
  for _ in range(64):
   data=rng.normal(size=(64,12,16,64))
   # Rank the chosen track against 63 neighbors. Derive all label scores independently by sorting.
   def gate(d):
    v=d.argsort(axis=-1).argsort(axis=-1).mean(2)/63.
    a=v.mean(1)
    return ((a[:,0]>=.57)&((v[:,:,0]>.5).sum(1)>=8)&((a>=a[:,:1]).sum(1)<=3)).sum()
   counts[0]+=gate(data)
   data[:,:,:,0]+=1
   counts[1]+=gate(data)
   # scan-wise wrong time schedules, permuting first 12 offsets
   shifted=rng.permuted(np.broadcast_to(np.arange(12),(64,12)),axis=1)
   d=(shifted-np.arange(12)[None,:])%64
   counts[2]+=gate(np.take_along_axis(data,(np.arange(64)[None,None,None,:]+d[:,:,None,None])%64,axis=3))
  print('preflight',seed,'noise planted clock',counts)
  assert counts[1]>4000 and max(counts[0],counts[2])<250
if __name__=='__main__':preflight()
