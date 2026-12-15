"""Post-hoc diagnostics only. No changes to the forecast."""
from forecast import *
def injection(z,track,rng):
 # Match raw central power and 63 displacements without loading >1 GB.
 # Draw 4096 translated tracks, then swap row order within each scan.
 n=len(z);i=np.arange(n)[None,:,None,None];j=np.arange(16)[None,None,:,None]
 k=np.rint(track/m.df).astype(int)+8192
 hits=np.zeros(6,int);overlap=0
 for _ in range(64):
  offsets=rng.integers(-5300,5301,(64,1,1,1))+np.r_[0,np.arange(-31,0)*32,np.arange(1,33)*32]
  idx=k[None,:,:,None]+offsets
  assert idx.min()>=1 and idx.max()<=16382
  shuffled=np.take_along_axis(idx,rng.permuted(np.broadcast_to(j,(64,n,16,1)),axis=2),axis=2)
  overlap+=(abs(shuffled-idx[:,:,:,:1])<=1).sum()
  disjoint=np.roll(idx,8,axis=2)
  assert np.min(abs(disjoint-idx[:,:,:,:1]))>1
  def score(ix,inject):
   a=sum(z[i,j,ix+c]for c in (-1,0,1)).sum(2)
   if inject:a+=3*(abs(ix-idx[:,:,:,:1])<=1).sum(2)
   b=a.sum(1)
   return ((m.scale(b)>4)&(b[:,0]>b[:,1:].max(1))&(3*(m.scale(a)>0).sum(1)>=2*n)).sum()
  hits+=np.array([score(ix,add) for ix in (idx,shuffled,disjoint)for add in (False,True)])
 print(n,'translated, planted, shuffled, shuffled planted, half-turn, half-turn planted',hits, 'shuffle overlap fraction',round(overlap/(4096*16*n),5))
 assert hits[1]>3900 and max(hits[0],hits[2],hits[4],hits[5])<300
def manual(a):
 # Independent robust statistic.
 mid=np.median(a[:,1:],1)
 sig=np.median(abs(a[:,1:]-mid[:,None]),1)*1.4826022185
 return (a[:,0]-mid)/sig
def cross(z,t):
 y=z+np.roll(z,1,2)+np.roll(z,-1,2)
 i=np.arange(len(z))[:,None,None];j=np.arange(16)[None,:,None]
 out=[]
 for track in t:
  ix=np.rint(track/m.df).astype(int)+8192
  a=y[i,j,ix[:,:,None]+m.shifts].sum(1)
  b=a.sum(0,keepdims=True)
  s=manual(b)[0]
  vote=manual(a)
  k=(b[0,1:]>=b[0,0]).sum()
  out.append((s>4)and(k<=15)and(3*(vote>0).sum()>=2*len(a)))
 return np.array(out)
def main():
 a=np.load('tracks.npy');z=m.standard(np.load(p/'window.npz')['y'].astype(float))
 rng=np.random.default_rng(8827)
 for name,q in [('image',a[1]),('linear',a[0])]:
  print(name)
  for ii in test:
   injection(z[ii],q[ii],rng)
   r=m.ap(z[ii],q[ii])
   print('leave one out',np.round([m.stats(np.delete(r,i,axis=0))[0]for i in range(len(ii))],4))
  print('without scans 39,40',m.stats(r[2:])[:4])
 x,y=[cross(z[ii],a[2::16][:,ii])for ii in test]
 print('off late both',x.sum(),y.sum(),(x&y).sum())
 assert (x.sum(),y.sum())==(678,12)
if __name__=='__main__':main()
