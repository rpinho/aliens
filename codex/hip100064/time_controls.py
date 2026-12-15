import numpy as np
def check():
 rng=np.random.default_rng(8345)
 n=2048;bs=32
 cnt=np.zeros(4,int)
 for i in range(n//bs):
  z=rng.normal(size=(bs,3,10,30))
  k=rng.integers(0,10,size=(bs,3,1))+np.arange(10)[None,None,:]+2
  # Inject a positive test track, compare against circularly displaced rows.
  b=np.arange(bs)[:,None,None];s=np.arange(3)[None,:,None];u=np.arange(10)[None,None,:]
  def score(z,a):
   return sum(z[b,s,a,k+j]for j in (-1,0,1)).sum((1,2))/np.sqrt(90)
  val=score(z,u)
  cnt[0]+=(val>3).sum()
  z[b,s,u,k]+=4
  pos=score(z,u);cnt[1]+=(pos>3).sum()
  idx=(u+rng.integers(2,9,(bs,3,1)))%10
  cnt[2]+=(score(z,idx)>3).sum()
  # Nearest cyclic shift overlaps nine of the ten three-channel apertures.
  cnt[3]+=(score(z,(u+1)%10)>3).sum()
 print('check planted time shifts',cnt)
 assert cnt[0]<12 and cnt[1]==n and cnt[2]<12 and cnt[3]>2040
if __name__=='__main__':check()
