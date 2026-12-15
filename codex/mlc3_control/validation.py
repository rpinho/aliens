"""Supplementary cross-band test. This cannot change the forecast."""
from forecast import *
def controls_new():
 rng=np.random.default_rng(59265)
 n=2048
 # Record genuine cross-band injections and scan-wise shuffles at reduced bandwidth.
 tally=np.zeros((5,2),int)
 for i in range(0,n,16):
  x=rng.integers(-30,30,(16,6,1));v=rng.uniform(.025,.085,x.shape)
  k=128-np.rint(2.5*x+2.5+2.5*v*dt*(np.arange(16)-7.5)/abs(df)).astype(int)
  y=rng.normal(size=(16,6,16,256));p=y.copy()
  np.put_along_axis(p,k[...,None],5.,axis=-1)
  for j,idx in enumerate((k,k+12,k,k[:,rng.permutation(6)],k[:,[1,3,4,5,2,0]])):
   z=y if j==2 else p
   accepted=[]
   for clipped in (False,True):
    g,a,s,_=score(z,idx,3,clipped,np.arange(4,27,4))
    accepted.append((g>4)&(a==0)&(np.sum(s>0,axis=-1)>=4))
   tally[j,0]+=accepted[0].sum();tally[j,1]+=(accepted[0]&accepted[1]).sum()
 print('planted, shifted, noise, shuffled, six-cycle. Primary and both',tally.tolist())
 assert tally[0,1]>=1946 and max(tally[1:3,1])<21
 assert np.array_equal(np.rint([-2.5,-1.5,.5,1.5,2.5]),[-2,-2,0,2,2])
 # A narrow cutout and a full spectrum with the same artificial line must agree.
 for n in [2400,16384]:
  t=np.zeros((16,n));t[:,n//2-18]=10
  assert best_center(t)==(40.,-18)
def best_center(t):
 from independent import best
 a,drift,b=best(t)
 return a,b
def check(cache):
 k=np.array(json.load(open('forecast.json'))['cross']['idx'])
 x=np.array([np.load(cache/f'{u}.npy',allow_pickle=False)for u in range(72355,72366,2)],float)
 med=np.median(x,axis=2,keepdims=True)
 z=(x-med)/(1.4826022185*np.median(abs(x-med),axis=2,keepdims=True))
 late=json.load(open('late.json'))['cross']
 r=np.r_[0,np.arange(32,6049,4),-np.arange(32,6049,4)]
 for key,sc in [('all',list(range(6))),('consistent',[1,2,4,5])]:
  for w in [1,3,5]:
   val=np.zeros((len(sc),16,len(r)))
   matrix=[]
   for a,i in enumerate(sc):
    t=np.array([np.convolve(row,np.ones(w),'same')for row in z[i]])
    val[a]=t[np.arange(16)[:,None],k[i,:,None]+r]
    matrix.append([t[np.arange(16),k[j]].sum()for j in sc])
   if w==3:
    sums=np.array([sum(matrix[i][j]for i,j in enumerate(pm))for pm in itertools.permutations(range(len(sc)))])
    assert int(sum(sums>=sums[0]-1e-8))==late[key+'_perm']
   for clip in [0,1]:
    measured=(np.clip(val,-4.,4.)if clip else val).sum(axis=(0,1))
    mid=np.median(measured[1:])
    scaled=(measured[0]-mid)/np.median(abs(measured[1:]-mid))/1.4826022185
    report=late[f'{key}_{w}_{clip}']
    assert abs(scaled-report['score'])<1e-8 and int(sum(measured[1:]>=measured[0]))==report['ties']
 print('all twelve independent scores, ranks and both scan orderings verified')
if __name__=='__main__':
 import sys
 controls_new()
 check(Path(sys.argv[1]))
