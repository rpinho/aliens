from method import *
rng=np.random.default_rng(414)
def run():
 n=2048;bs=32;counts=np.zeros(5,dtype=int)
 for _ in range(n//bs):
  z=rng.standard_normal((bs,16,2112),dtype=np.float32)
  rr=rng.integers(0,len(rates),size=bs)
  k=rng.integers(-1024,1024,size=bs)
  a=np.arange(bs)[:,None];b=np.arange(16)[None,:]
  p=z.copy();p[a,b,1056+k[:,None]+offsets[rr]]+=5
  q=z.copy();q[a,b,rng.integers(32,2080,size=(bs,16))]+=5
  score,bins,r=search(standard(np.concatenate([z,p,q])))
  v=score.reshape(3,bs)
  counts[:3]+=(v>8).sum(1)
  counts[3]+=np.sum(bins[bs:2*bs,0]==k)
  counts[4]+=np.sum(abs(r[bs:2*bs,0]-rates[rr])<.03)
 print('null,planted,scrambled,exact bin,rate accuracy',counts)
 assert counts[0]<3 and counts[2]<3 and counts[1]>=2040 and min(counts[3:])>=2020
 t=np.array([0.,800.,1600.]);f=rng.uniform(-2000,2000,(n,1))+rng.uniform(-.3,.3,(n,1))*t
 r=(f[:,1:2]-f[:,:1])/800+rng.uniform(-.005,.005,(n,3))
 assert np.all(fit(t,f,r)[2])
 shuffled=f.copy();shuffled[:,1]=rng.permutation(shuffled[:,1]);false=fit(t,shuffled,r)[2].sum()
 print('random scan pair',false);assert false<20
 # Independent test for direction and time offsets of the OFF score
 for i in range(2048):
  t2=t+400.;m=(f[i,1]-f[i,0])/800
  q=np.zeros((3,16,10400),np.float32)
  bins=5200+np.rint((f[i,0]+m*(t2[:,None]+x))/df).astype(int)
  rows=np.arange(16)[None,:];scans=np.arange(3)[:,None]
  q[scans,rows,bins]=3
  v,k,w=predict(q,t2,t,f[i],m)
  assert v>3 and k==0 and np.all(w>0)
  if i%2==1:q=q[:,::-1,:]
  assert predict(np.roll(q,200,-1),t2,t,f[i],m)[0]<3
 print('OFF interpolation and distant-shift controls passed')
if __name__=='__main__':run()
