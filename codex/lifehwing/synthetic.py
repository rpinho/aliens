from judge import *
def simulate():
 rng=np.random.default_rng(691)
 # Directly exercise same robust fitter, exact common slope and correlated noise.
 arr=[]
 n=4096
 for mode in [1,2]:
  out=[];exact=[]
  for i in range(n):
   a=np.r_[np.linspace(3.85,4.32,6),np.linspace(3.84,4.37,7)]
   t=(np.arange(13)<6).astype(float)
   x=np.log(a/4.1)
   flux=np.exp(rng.uniform(-2,2)*x+rng.uniform(-.9,.9)*x*x*(mode==2))
   base=np.column_stack([np.arange(13),a,t,flux,flux*1.35])
   log=np.log(.96)
   base[:,3:5]*=np.exp(t[:,None]*log)
   y=fit(base,mode);exact.append(abs(y-log).max())
   base[:,3:5]*=np.exp(.008*rng.normal(size=(13,1))+.008*rng.normal(size=(13,2)))
   if i%4==0:base[rng.integers(13),3:5]*=1.2
   recovered=np.exp(fit(base,mode));rev=np.exp(fit(np.column_stack([base[:,:2],1-t,base[:,3:]]),mode))
   assert np.allclose(recovered*rev,1,atol=1e-8)
   out.append((max(recovered)<.98,max(recovered/.96)<.98,max(rev)<.98))
  a,b,c=np.mean(out,axis=0)
  arr.append(dict(deg=mode,n=n,worst=max(exact),detection=a,false=b,reversed=c))
  assert max(exact)<1.e-10 and a>.8 and b<.05
 save('simulations',arr)
if __name__=='__main__':simulate()
