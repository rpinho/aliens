from common import *
grid=np.arange(low+1024-mid,high-1024-mid)
exclude=[0,dc-mid,650000-mid]
valid=np.min(abs(grid[:,None]-exclude),1)>4096
assert valid.sum()==len(grid)-3*8193
def harmonics():
 return np.array([np.arange(-8,4)*s for s in [87500,87547]])[:,np.r_[0:7,9:12]]
def compress():
 raw=np.load('full.npz');a=raw['tracks'];p=raw['coarse']
 assert a.shape==(32,len(grid)) and p.shape==(32,505)
 assert np.isfinite(a).all()
 idx,cols=np.where((a>8)&valid)
 # Preserve all >8 cells, the maxima and exact harmonic controls
 rng=np.random.default_rng(1741)
 sets=harmonics()
 pool=np.flatnonzero(valid&(np.min(abs(grid[:,None]-sets.ravel()),1)>128))
 ctrl=rng.choice(pool,size=(4096,10))
 harmonic=a[:,sets-grid[0]]
 neg=np.stack([a[:,ctrl][g].max((0,2)) for g in [old,new]])
 assert np.all(valid[sets-grid[0]])
 np.savez_compressed('summary.npz',idx=idx,cols=cols,p=p,amp=a[idx,cols],harmonic=harmonic,negative=neg)
def controls():
 rng=np.random.default_rng(2026)
 # 4096 complete arrays of synthetic displacement tracks, 32 scans, 128 trial offsets.
 for level in [0,12]:
  hits=0;mist=0
  for _ in range(64):
   a=rng.standard_normal((64,32,128))
   t=rng.integers(0,128,64)
   a[np.arange(64)[:,None],np.arange(32)[None,:],t[:,None]]+=level
   def test(u):
    return (((u[:,old]>8).sum(1)>=6)&((u[:,new]>8).sum(1)>=4)).any(1).sum()
   hits+=test(a)
   mist+=test(np.take_along_axis(a,(np.arange(128)+rng.integers(0,128,(64,32,1)))%128,2))
  print('injection',level,'hits and scrambled',hits,mist)
  assert hits==(4096 if level else 0) and mist==0
def measure():
 d=np.load('summary.npz')
 idx=d['idx'];cols=d['cols'];amp=d['amp'];p=d['p']
 print('tested offsets',sum(valid),'cells over 8',len(idx))
 assert np.all(valid[cols]) and np.all(amp>8)
 def count(sub,i=idx,j=cols):
  return np.bincount(j[np.isin(i,sub)],minlength=len(grid))
 a=count(old);b=count(new)
 print('max coincident old new all',a.max(),b.max(),(a+b).max(),'pass old new both',sum(a>=6),sum(b>=4),sum((a>=6)&(b>=4)))
 if len(cols):print('strongest excess',amp.max(), 'at offset',int(grid[cols[amp.argmax()]]))
 print('coarse repeated feature bins ≥8 strong rows on ≥3 scans, lower edges')
 flags=p>=8
 print([(int(low+2048*j),int(flags[old,j].sum()),int(flags[new,j].sum()))for j in np.flatnonzero(flags.sum(0)>=3)])
 print('per scan >8 count old new',np.bincount(idx,minlength=32))
 neg=d['negative']
 for j,s in enumerate([87500,87547]):
  for l,sub in enumerate([old,new]):
   h=d['harmonic'][sub,j]
   mx=neg[l];score=h.max()
   print('spacing',s,'scans',len(sub),'peak',round(float(score),4),'as strong',sum(mx>=score),'of 4096')
 rng=np.random.default_rng(6282)
 # Sparse cyclic shifts within tested offsets, exact preservation of each scan's hit pattern.
 indices=np.flatnonzero(valid);offset=np.searchsorted(indices,cols)
 stats=[]
 for i in range(4096):
  j=(offset+rng.integers(0,len(indices),32)[idx])%len(indices)
  _,inv=np.unique(j,return_inverse=True)
  n1=np.bincount(inv[np.isin(idx,old)],minlength=len(np.unique(j)))
  n2=np.bincount(inv[np.isin(idx,new)],minlength=len(np.unique(j)))
  stats.append([np.max(n1+n2,initial=0),sum((n1>=6)&(n2>=4))])
 print('randomized max repeated, trials pass',np.max(stats,0)[0],sum(np.array(stats)[:,1]>0))
if __name__=='__main__':
 controls()
 if '--full' in sys.argv:compress()
 measure()
