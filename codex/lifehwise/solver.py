from template import *
from scipy.optimize import linprog
def select(blue,cold,lower,upper):
 # Per block shape N,T, allow separate nonnegative warm scale for each N;
 # common cold normalization. No optical constraints in rejections.
 # blue and cold have shape P,T, lower+upper N,T 
 a=lower[:,None,:]/blue[None,:,:];b=upper[:,None,:]/blue[None,:,:]
 c=cold/blue
 vmax=np.min(upper,axis=0)[None,:]/cold
 hi=vmax.min(axis=1);lo=np.zeros_like(hi)
 for i in range(c.shape[1]):
  d=c-c[:,i,None]
  y=(b-a[:,:,i,None]).min(axis=0)
  # lower_i - c_i*b0 <= upper_j - c_j*b0, hence (c_j-c_i)*b0<=upper_j-lower_i
  safe=np.where(d!=0,d,1)
  hi=np.minimum(hi,np.where(d>0,y/safe,np.inf).min(1))
  lo=np.maximum(lo,np.where(d<0,y/safe,-np.inf).max(1))
  hi[np.any((d==0)&(y< -1.e-10),axis=1)]=-1
 return lo,hi
def simulate():
 rng=np.random.default_rng(19315);n=8192
 results=[]
 for nobs in [2,4]:
  blue=rng.uniform(.1,2,size=(1,nobs));cold=rng.uniform(.1,2,size=(1,nobs))
  count=reverse=shuffled=0;lp=[]
  for i in range(n):
   mix=rng.uniform(0,5,size=(3,2));mix[:,1]=mix[0,1]
   true=mix@np.vstack([blue,cold])
   for mode,y in [('ok',true),('bad',true*np.array([-1.,1.,1.])[:,None]),('shuf',rng.permutation(true.ravel()).reshape(true.shape))]:
    left=y-.02;right=y+.02
    lo,hi=select(blue,cold,left,right);ok=lo[0]<=hi[0]+1.e-9
    count+=int(ok and mode=='ok');reverse+=int(ok and mode=='bad');shuffled+=int(ok and mode=='shuf')
    if mode=='ok':assert lo[0]-1e-7<=mix[0,1]<=hi[0]+1e-7
    if i<64:
     A=np.c_[np.kron(np.eye(3),blue.T),np.tile(cold.T,(3,1))]
     lp.append(linprog(np.zeros(4),A_ub=np.vstack([A,-A]),b_ub=np.r_[right.ravel(),-left.ravel()],method='highs').success==ok)
  assert count==n and reverse==0 and shuffled<n*.05 and all(lp)
  results.append(dict(bands=nobs,n=n,positive=count,negative=reverse,shuffled=shuffled,agreed=sum(lp)))
 write('tests.csv',results)
if __name__=='__main__':simulate()
