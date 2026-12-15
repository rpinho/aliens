import numpy as np,csv,hashlib
from pathlib import Path
from scipy.stats import rankdata
def ranks(x):
 m=np.where(x<0,np.nan,x.astype(float))
 z=rankdata(m,axis=-1,nan_policy='omit')
 return z/np.isfinite(z).sum(-1,keepdims=True)-.5
def metric(a,b,axis=(-2,-1)):
 acc=np.where(np.isfinite(a)&np.isfinite(b)&(np.abs(a)<.4),1.,0.)
 def center(x):
  y=np.where(acc,x,0)
  return (y-y.sum(axis,keepdims=True)/np.maximum(1,acc.sum(axis,keepdims=True)))*acc
 v,w=center(a),center(b)
 return (v*w).sum(axis)/np.sqrt(np.maximum(1e-15,(v*v).sum(axis)*(w*w).sum(axis)))
def control():
 rng=np.random.default_rng(190383);counts=np.zeros(4,int)
 for _ in range(64):
  a=rng.lognormal(size=(32,4,170))
  off=rng.integers(0,9,size=32);s=rng.choice([-1,1],32)
  m=np.stack([r[:,k:k+162][:,::d]for r,k,d in zip(a,off,s)])
  y=ranks((np.log(m)*30+120+rng.normal(0,2,m.shape)).clip(0,255).astype(int))
  for i,v in enumerate((a,rng.lognormal(size=a.shape),rng.permuted(a,axis=2))):
   x=np.lib.stride_tricks.sliding_window_view(ranks(v),162,axis=-1).swapaxes(1,2)
   b=np.concatenate([metric(y[:,None],x),metric(y[:,None],x[...,::-1])],axis=1)
   counts[i]+=int((b.max(1)>.5).sum())
   if i==0:counts[3]+=int((b.argmax(1)==off+9*(s==-1)).sum())
 assert counts[0]>=1946 and counts[3]>=1946 and max(counts[1:3])<21
 print('Controls',counts)
def register(panel,raw,half):
 approx=int(round(2*half/2.7939677238464355))
 # Each selected display pixel maps to a source channel. Analyze unique source bins for wide plot.
 def mapping(n,delta,direction):
  if n<770:
   x=np.rint((np.arange(n)+.5)*774/n).astype(int)
   j=np.arange(n)
  else:
   x=np.arange(1,775)
   j=np.floor(x*n/774).astype(int)
  idx=2048+delta+direction*(j-n//2)
  return x,idx
 settings=[]
 for n in range(approx-4,approx+5):
  x,_=mapping(n,0,1)
  y=ranks(panel[0][:,x])
  for direction in (1,-1):
   js=np.stack([mapping(n,delta,direction)[1]for delta in range(-4,5)])
   v=raw[0][:,js].transpose(1,0,2)
   cor=metric(y[None],ranks(v))
   settings.extend([(round(float(r),6),n,off,direction)for off,r in zip(range(-4,5),cor)])
 best=max(settings)
 x,j=mapping(*best[1:]);y=ranks(panel[:,:,x]);v=ranks(raw[:,:,j])
 c=metric(y[:,None],v[None])
 # Remove per-frequency temporal medians with a shared mask.
 usable=np.where(np.isfinite(y).any(axis=1,keepdims=True),y,0.)
 a=y-np.nanmedian(usable,axis=1,keepdims=True);b=v-np.nanmedian(v,axis=1,keepdims=True)
 a=np.where(abs(y)<.4,a,np.nan)
 r=metric(a[:,None],b[None])
 return best,c,r
def run(base):
 data=np.load(base/'windows.npz');spans=list(csv.DictReader(open(base/'spans.csv')))
 keys=np.load('panels.npz');mapping=['e','d','h','f','b','i','c']
 with open('matches.csv','w')as f:
  w=csv.writer(f);w.writerow('case panel width off sign first_min held_min best_wrong correct_order diff_min diff_max_wrong'.split())
  for k,h in enumerate([250,250,397,250,250,1442,250],1):
   cid='G21-0'+str(k)
   a=np.stack([data[cid+'_'+r['scan']]for r in spans if r['case']==cid and not r['target'].endswith('C07')])
   assert a.shape==(6,16,4097)
   best,c,r=register(keys[str(k)],a,h)
   sel=~np.eye(6,dtype=bool)
   z=[cid,mapping[k-1],*best[1:],best[0],round(float(np.diag(c)[1:].min()),6),round(float(c[sel].max()),6),int(sum(c.argmax(1)==np.arange(6))),round(float(np.diag(r)[1:].min()),6),round(float(r[sel].max()),6)]
   print(z);w.writerow(z)
   np.savetxt(cid+'.csv',np.r_[c,r],delimiter=',',fmt='%.6f')
if __name__=='__main__':
 import sys
 control()
 run(Path(sys.argv[1]) if len(sys.argv)>1 else Path('../radio_recovery'))
