import numpy as np
from scipy.stats import rankdata
def ranks(power):
 return (rankdata(power,axis=1)-.5)/power.shape[1]
def assess(r,on,channel,bound):
 ids=np.arange(len(channel))
 assert r.shape[0]==len(on)*16 and np.min(channel)>bound+4 and np.max(channel)<r.shape[1]-bound-4
 band=r[ids[:,None],channel[:,None]+np.arange(-bound-4,bound+5)]
 x=band.reshape(len(on),16,-1).mean(axis=1)
 c=np.cumsum(np.pad(x,((0,0),(1,0))),axis=1)
 result=[]
 for w in [1,3,5,9]:
  ix=np.arange(2*bound+1)+4
  p=(c[:,ix+w//2+1]-c[:,ix-w//2])/w
  s=np.abs(np.arange(-bound,bound+1))
  a=[]
  for subset in (on,~on):
   score=np.median(p[subset],axis=0)
   ref=score[bound]
   a.extend([ref,np.mean(score[s>=5]>=ref-1.e-10),np.mean(score[(s>0)&(s<=20)]>=ref-1.e-10)])
  result.append(a)
 return np.array(result)
def passgate(a):return np.max(a[1:3,[1,4]])<.01
