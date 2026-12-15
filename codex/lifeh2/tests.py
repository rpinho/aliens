from compare import *
def check():
 # Exact synthetic zero-rate, injected, sign-reversed and permuted instances.
 u=np.random.default_rng(777112);n=8192
 x=np.cumsum(u.uniform(.05,1,(n,12)),axis=1);a=u.uniform(-1,1,(n,1));base=u.normal(size=(n,1));s=u.uniform(.11,.4,(n,1));d=x-x[:,:1]
 noise=u.uniform(-.04,.04,x.shape);err=.05
 def speed(y):
  delta=abs(x[:,:,None]-x[:,None,:])
  return np.max(np.maximum(0,y[:,:,None]-y[:,None,:]-2*err)/np.where(delta==0,np.inf,delta),axis=(1,2))
 static=speed(base+noise)
 rise=base+noise+s*d;v=speed(rise)
 inv=speed(-rise)
 assert np.all(static==0)and np.all(v>0)and np.allclose(v,inv)
 assert np.all(v<=s[:,0]+1e-9)
 for j in range(32):assert abs(lp(x[j],rise[j]-err,rise[j]+err)-v[j])<1e-6
 d0=inputs(True)[ID];epoch,w,f,_=samples(d0)
 t,r,z=bounds(w,f,1.25);ref,ij,_,_=solve(epoch,*z['g'])
 lo,hi=[value[ij]for value in z['g']]
 # Conditional rearrangement of the single optimal optical shape only.
 diff=np.abs(epoch[:,None]-epoch);np.fill_diagonal(diff,np.inf)
 dist=[]
 for i in range(n//64):
  perm=np.argsort(u.random((64,len(epoch))),axis=1)
  sim=np.maximum(0,(lo[perm][:,:,None]-hi[perm][:,None,:])/diff).max(axis=(1,2))
  dist.extend(sim)
 rates=read('rates.csv');fields=[v for v in rates if v['source']!=ID and v['quantity']=='g' and v['rate']]
 out=dict(n=n,static_hits=int(sum(static>0)),detected=int(sum(v>0)),reversed=int(sum(inv>0)),lp=32,scrambled_ge=int(sum(np.array(dist)>=ref-1e-9)),control_n=len(fields),control_ge=sum(float(q['rate'])>=ref-1e-8 for q in fields))
 write('trials.csv',[out])
 # Alternative joint bound check based on adjacent propagation for scalar components.
 for a,b,name in [(z['lnscale'][0],z['lnscale'][1],'lnscale'),(z['ebv'][0],z['ebv'][1],'ebv'),(z['g'][0],z['g'][1],'g')]:
  optimum=solve(epoch,a,b)[0]
  def viable(v):
   l=a[:,0];h=b[:,0];valid=l<=h
   for j,k in enumerate(np.diff(epoch),start=1):
    l=np.maximum(a[:,j],l-k*v)
    h=np.minimum(b[:,j],h+k*v)
    valid&=l<=h+1e-9
   return valid.any()
  assert viable(optimum+1e-6)and not viable(optimum-1e-6)
 assert abs(float(read('joint.csv')[0]['joint'])-.19569128)<1e-6
if __name__=='__main__':check()
