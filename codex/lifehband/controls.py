from prep import *
def test():
 rg=np.random.default_rng(874)
 n=8192
 def sample(a,b):return rg.uniform(a,b,n)
 # For positive dust amplitudes and same normalized mixture, construct exact two-band data
 x=sample(2,3.7);y=sample(4.5,5)
 A0=sample(16,39)
 T=510*(A0/33)**.25
 U=A0*sample(1.0001,1.02)
 Tmax=510*(U/33)**.25
 star1=sample(.4,.75);star2=sample(.12,.29)
 s1=np.zeros(n);s2=np.zeros(n)
 for _ in range(4):
  z=T*sample(.6,1)
  scale=sample(.2,3)/bb(y,z)
  s1+=scale*bb(x,z);s2+=scale*bb(y,z)
 ratio=sample(1.,4.)
 F=A0*star1+s1*ratio
 G=A0*star2+s2
 Q=bb(x,Tmax)/bb(y,Tmax)
 def estimate(F,G,Q0):
  assert np.all(G-U*star2>0)
  return np.maximum(1,np.minimum(F/G,(F-U*star1)/(G-U*star2))/Q0)
 bound=estimate(F,G,Q)
 assert (bound<=ratio).all()
 # Force lower bound > requested factor.
 Fbad=np.maximum(G*Q*ratio,U*star1+(G-U*star2)*Q*ratio)+1.e-4
 assert (estimate(Fbad,G,Q)>ratio).all()
 # Saturation for the true cap single component
 q=bb(x,T)/bb(y,T)
 U=A0
 F=A0*star1+s2*q*ratio
 assert np.all(star1>=q*ratio*star2)
 assert max(abs(estimate(F,G,q)-ratio))<1.e-10
 perm=rg.permutation(n)
 assert np.all((abs(estimate(F,G,q)-ratio[perm])<1.e-10)==(perm==np.arange(n)))
 print('ratio synthetic positive, impossible, saturation, scramble nonfixed',n,n,n,sum(perm!=np.arange(n)))
if __name__=='__main__':test()
