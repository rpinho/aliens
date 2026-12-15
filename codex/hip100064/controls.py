import numpy as np
offs=np.r_[0,np.arange(-6300,-700,10),np.arange(710,6301,10)]
assert len(offs)==1121
def score(x):
 a=x.sum(axis=1)/np.sqrt(x.shape[1]);q=a.sum(0)/np.sqrt(3)
 b=int((q[1:]>=q[0]).sum())
 return q[0],b,a[:,0],bool(q[0]>3 and b<=11 and (a[:,0]>0).sum()>=2)
def vote(z,centers,w):
 a=np.arange(3)[:,None,None];b=np.arange(z.shape[1])[None,:,None]
 return sum(z[a,b,centers[:,:,None]+offs+i] for i in range(-(w//2),w//2+1))/np.sqrt(w)
def tests():
 rng=np.random.default_rng(51423);v=np.zeros(4,int)
 for i in range(2048):
  d=rng.normal(size=(3,10,1121));v[0]+=score(d)[3]
  f=d.copy();f[:,:,0]+=2;v[1]+=score(f)[3]
  v[2]+=score(np.roll(f,23,axis=2))[3]
  f[1:,:,0]=-1;f[0,:,0]=10;v[3]+=score(f)[3]
 assert v[0]<12 and v[1]==2048 and v[2]<12 and v[3]==0
 print('2048 tests each noise planted scrambled single',v,flush=True)
 z=np.zeros((3,10,16001),dtype='f4')
 for j in range(2048):
  c=rng.integers(-250,250,size=(3,10))+8000
  a=np.arange(3)[:,None];b=np.arange(10)[None,:]
  z[a,b,c]=6
  q,h,r,passed=score(vote(z,c,3))
  assert passed and h==0 and abs(q-6*np.sqrt(10))<.0001
  assert not score(vote(z,c+3,3))[3]
  z[a,b,c]=0
 print('2048 injected row tracks and displaced controls passed',flush=True)
if __name__=='__main__':tests()
