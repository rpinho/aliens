from method import *
rng=np.random.default_rng(414)
def run():
 n=2048;bs=32;counts=np.zeros(5,dtype=int)
 for _ in range(n//bs):
  z=rng.standard_normal((bs,16,1100),dtype=np.float32)
  rr=rng.integers(0,len(rates),size=bs)
  k=rng.integers(-512,512,size=bs)
  a=np.arange(bs)[:,None];b=np.arange(16)[None,:]
  p=z.copy();p[a,b,550+k[:,None]+offsets[rr]]+=5
  q=z.copy();q[a,b,rng.integers(38,1062,size=(bs,16))]+=5
  score,bins,r=search(standard(np.concatenate([z,p,q])))
  v=score.reshape(3,bs)
  counts[:3]+=(v>10).sum(1)
  counts[3]+=np.sum(bins[bs:2*bs,0]==k)
  counts[4]+=np.sum(abs(r[bs:2*bs,0]-rates[rr])<.03)
 print('null,planted,scrambled,exact bin,rate accuracy',counts)
 assert counts[0]<3 and counts[2]<3 and counts[1]>=2040 and min(counts[3:])>=2020
 t=np.array([0.,800.,1600.]);f=rng.uniform(-2000,2000,(n,1))+rng.uniform(-.3,.3,(n,1))*t
 r=(f[:,1:2]-f[:,:1])/800+rng.uniform(-.005,.005,(n,3))
 assert np.all(fit(t,f,r)[2])
 shuffled=f.copy();shuffled[:,1]=rng.permutation(shuffled[:,1]);false=fit(t,shuffled,r)[2].sum()
 print('random scan pair',false);assert false<20
 cnt=np.zeros(4,int)
 for i in range(2048):
  t2=t+400.;m=(f[i,1]-f[i,0])/800
  # Small stationary grid for paired noisy, planted, wrong-frequency and scrambled tests
  q=rng.standard_normal((3,16,1024),dtype=np.float32)
  base=rng.uniform(-24,24)
  freq=(base+m*(t2[:,None]+x-1200.))
  k=512+np.rint(freq/df).astype(int)
  rows=np.arange(16)[None,:];scans=np.arange(3)[:,None]
  p=q.copy();p[scans,rows,k]+=2
  s=q.copy();s[scans,rows,rng.integers(100,925,size=k.shape)]+=2
  d=np.r_[0,-np.arange(32,321,4),np.arange(32,321,4)]
  for j,(u,o) in enumerate(((q,freq),(p,freq),(p,freq+df*36),(s,freq))):
   cnt[j]+=stats(ap(u,o,d=d))[3]
 print('noise, injected, wrong frequency, scrambled tests',cnt)
 assert cnt[1]>=1946 and max(cnt[[0,2,3]])<=20
 assert len(shifts)==3011 and shifts.min()==-6048 and shifts.max()==6048
 if __debug__:
  q=np.zeros((2,16,16384));q[:,:,8192]=4
  assert np.all(ap(q,np.zeros((2,16)))[:,0]==64)
  assert np.all(ap(q,np.full((2,16),df*2))[:,0]==0)
if __name__=='__main__':run()
