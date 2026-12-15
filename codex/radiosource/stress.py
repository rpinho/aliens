from census import *
def reduce():
 a=np.load('full.npz')['tracks']
 b=a[:,valid]
 idx,col=np.where(b>5)
 np.savez_compressed('tails.npz',idx=idx,col=col,v=b[idx,col],top=b.max(1),arg=grid[valid][b.argmax(1)],scale=1.4826*np.median(abs(b-np.median(b,1)[:,None]),1))
def stats():
 a=np.load('tails.npz')
 idx=a['idx'];col=a['col'];v=a['v']
 i=a['top'].argmax()
 print('maximum',round(float(a['top'][i]),5),'offset',a['arg'][i],'scan',26+i)
 print('per-scan maximum',a['top'].round(3))
 print('robust score scale range',np.percentile(a['scale'],[0,50,100]).round(4))
 n=valid.sum();rng=np.random.default_rng(132)
 for level in [5,6,7]:
  keep=v>level
  labels=idx[keep];off=col[keep]
  def counts(u):
   _,inv=np.unique(u,return_inverse=True)
   group=np.isin(labels,old)
   n=int(max(inv,default=-1))+1
   aa=np.bincount(inv[group],minlength=n);bb=np.bincount(inv[~group],minlength=n)
   return np.max(aa+bb,initial=0),sum((aa>=6)&(bb>=4))
  obs=counts(off);null=np.array([counts((off+rng.integers(0,n,32)[labels])%n)for _ in range(4096)])
  print('threshold',level,'cells',len(off),'max recurrence',obs[0],'joint',obs[1],'permuted as recurrent',sum(null[:,0]>=obs[0]))
if __name__=='__main__':
 if '--full' in sys.argv:reduce()
 stats()
