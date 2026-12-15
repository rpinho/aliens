from forecast import *
from itertools import permutations
def validate():
 rng=np.random.default_rng(1402)
 for n in [3,6]:
  count=np.zeros(4,int)
  for _ in range(4096):
   z=rng.standard_normal((n,16,128))
   def score(y,k):
    u=np.arange(n)[:,None,None];v=np.arange(16)[None,:,None]
    ix=(k[:,:,None]+np.arange(64)*2)%128
    a=sum(y[u,v,(ix+j)%128]for j in (-1,0,1)).sum(1)
    return m.stats(a)[3]
   k=rng.integers(0,128,size=(n,16))
   count[0]+=score(z,k)
   z[np.arange(n)[:,None],np.arange(16)[None,:],k]+=1
   count[1]+=score(z,k)
   count[2]+=score(z,np.roll(k,1,axis=0))
   count[3]+=score(z,k[:,::-1])
  print(n,'noise +1 cyclic reversed',count)
  assert count[1]>1000 and max(count[0],count[2],count[3])<120
def perm(z,t):
 k=np.rint(t/m.df).astype(int)+8192
 s=np.array([[(z[i,np.arange(16)[:,None],q[:,None]+[-1,0,1]]).sum()for q in k] for i in range(len(k))])
 vals=[s[np.arange(len(k)),order].sum()for order in permutations(range(len(k)))]
 return int(sum(v>=vals[0] for v in vals))
def pool(z,t):
 # Reuse all precomputed 3-channel powers across the direction sample.
 i=np.arange(len(z))[:,None];j=np.arange(16)[None,:]
 y=z+np.roll(z,1,2)+np.roll(z,-1,2)
 scores=[];hits=[]
 for k in np.rint(t/m.df).astype(int)+8192:
  p=y[i[:,:,None],j[:,:,None],k[:,:,None]+m.shifts].sum(1)
  s,c,n,g,sub=m.stats(p);scores.append(s);hits.append(g)
 assert np.allclose(m.ap(z,t[-1]),p,atol=1e-9)
 print('direction sample n, successes, scores 0/10/50/90/100',len(t),sum(hits),np.percentile(scores,[0,10,50,90,100]).round(4))
def assess():
 arr=np.load('tracks.npy')
 assert arr.shape==(11454,18,16)
 y=np.load(p/'window.npz')['y'];assert all(hashlib.sha256(b.tobytes()).hexdigest()==h['sha']for b,h in zip(y,js))
 z=m.standard(y.astype(float))
 hits=m.search(z[mask])[1]
 assert np.array_equal(hits[:,0],bins)
 for ii in test:
  u=z[ii]
  print('sequence',ii+27)
  for name,t0 in [('image',arr[1]),('linear',arr[0]),('median',np.median(arr[2:],axis=0))]:
   t=t0[ii]
   for width in [3,1,5]:
    res=m.ap(u,t,width)
    s,k,n,g,v=m.stats(res)
    print(name,width,round(s,4),k,n,g,np.round(v,3))
    if width==3:print('permutations >=',perm(u,t))
  delta=abs(np.rint(arr[1,ii]/m.df)-np.rint(arr[0,ii]/m.df))
  print('overlap',int(np.maximum(0,3-delta).sum()),'of',delta.size*3)
  pool(u,arr[2::16][:,ii])
if __name__=='__main__':
 validate();assess()
