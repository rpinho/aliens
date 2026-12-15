from rank import *
from pathlib import Path
import json, hashlib
ids=list(range(72367,72390,2))
def load():
 p=Path('../radionext')
 if (p/'window.npz').exists():
  h=json.loads((p/'headers.json').read_text())
  y=np.load(p/'window.npz')['y']
 else:
  p=Path('../../radionext/cache')
  h=[json.loads((p/f'{i}.json').read_text()) for i in ids]
  y=np.array([np.load(p/f'{i}.npy') for i in ids])
 assert y.shape==(12,16,16384) and np.isfinite(y).all()
 assert [int(x['id'])for x in h]==ids
 dig=[hashlib.sha256(x.tobytes()).hexdigest()for x in y]
 assert all(d==x['sha']for d,x in zip(dig,h))
 print('spectra',hashlib.sha256(''.join(dig).encode()).hexdigest())
 return [x['header']for x in h],y.astype(float)
def predict(h):
 dt=17.986224128;df=-2.835503418452676
 assert all(t['tsamp']==dt and t['foff']*1e6==df for t in h)
 t=np.array([a['tstart'] for a in h]);assert np.min(np.diff(t))>0
 x=(np.arange(16)-7.5)*dt
 u=(t[:,None]-57543.10008101852)*86400+x
 v=(t[:,None]-57543.13459490741)*86400+x
 k=np.rint((0.13864079263009943*u+24.25629869856174)/df)+np.rint(0.011356207985845208*v+5.285478606365896)
 return k.astype(int)+8192,u
grid=np.arange(-7000,7001,4);mid=1750
def cells(y,k,d,w=3):
 ix=k[:,:,None]+d
 assert ix.min()>=w//2 and ix.max()+w//2<y.shape[-1]
 return sum(y[np.arange(12)[:,None,None],np.arange(16)[None,:,None],ix+j]for j in range(-w//2+1,w//2+1))
def describe(label,q):
 a=q.mean(0)
 print(label,'win',round(a[mid],6),'rank',int((a>=a[mid]).sum()),'votes',int((q[:,mid]>.5).sum()))
def clocks(y,k,b):
 rng=np.random.default_rng(944)
 orders=rng.permuted(np.broadcast_to(np.arange(12),(4096,12)),axis=1)
 # Compare each wrong schedule to the same fixed rank pool, with identical rows using the original fractional score.
 all_clocks=np.array([cells(y,k[q],np.array([0]))[:,:,0]for q in orders[:1]])
 val=np.empty((12,16,12))
 for j in range(12):
  val[:,:,j]=cells(y,np.tile(k[j],(12,1)),np.array([0]))[:,:,0]
 cmp=beat(b,val)
 diag=beat(b,b,True)[:,:,mid]
 cmp[np.arange(12),:,np.arange(12)]=diag
 a=cmp.mean(1)[np.arange(12),orders].mean(1)
 assert np.array_equal(val[np.arange(12),:,orders[0]],all_clocks[0])
 print('broken clocks at least as strong',sum(a>=diag.mean()),'of 4096, percentiles',np.percentile(a,[0,50,99,100]).round(6))
 print('clock fixed point counts',np.bincount((orders==np.arange(12)).sum(1)))
 return sum(a>=diag.mean())
def calibrate(b,y,q):
 f=q.mean(0)
 for label,strength in [('transition',.090685+.065329+.108822),('comparison',.045158+.037299+.066061)]:
  for amp in [0,.25,.5,1,2]:
   v=b+np.median(y,2)[:,:,None]*strength*amp
   s=beat(b,v,True).mean(1)
   rank=len(f)-np.searchsorted(np.sort(f),s.mean(0))+(s.mean(0)>f)
   hit=(rank<=3)&(s.mean(0)>=.57)&((s>.5).sum(0)>=8)
   if amp==0:assert np.array_equal(hit,judge(q)[2])
   print(label,amp,'passes',hit.sum(),'median',round(np.median(s.mean(0)),6),'center',int(hit[mid]))
def replacement(y,k,b,u):
 # fixed rank pool for every offset, with no self correction for sub-grid searches
 vec=np.arange(-7000,7001)
 ranks=beat(b,cells(y,k,vec))
 c=np.arange(-53,54)*129
 ends=np.array([(a,d) for a in range(-48,49,4)for d in range(-48,49,4)])
 phase=(u-u[0].mean())/(u[-1].mean()-u[0].mean())
 off=np.rint(ends[:,0,None,None]*(1-phase)+ends[:,1,None,None]*phase).astype(int)
 means=np.zeros((2,len(ends),len(c)))
 for i in range(12):
  for j in range(16):
   means[i%2]+=ranks[i,j,off[:,i,j,None]+c+7000]/96.
 best=means.argmax(1)
 out=np.array([means[1-i,best[i],np.arange(len(c))]for i in range(2)])
 scores=out.mean(0)
 print('replacement first/last offsets',ends[best[:,53]].tolist(),'opposite split wins',out[:,53].round(6),'mean',round(scores[53],6),'rank',sum(scores>=scores[53]))
 print('replacement gain',round(scores[53]-beat(b,b,True)[:,:,mid].mean(),6))
 # single-scan maxima on full primary-relative row percentile scale
 c=np.arange(-27,28)*257
 ix=c[:,None]+np.arange(-128,129)
 rank2=beat(b,cells(y,k,np.arange(ix.min(),ix.max()+1))).mean(1)
 for i in range(12):
  v=rank2[i,ix-ix.min()]
  print('single',i+45,'shift',v[27].argmax()-128,'peak',round(v[27].max(),6),'rank',sum(v.max(1)>=v[27].max()))
def main():
 h,y=load();k,u=predict(h)
 print('predicted first and last relative bins',(k[:,[0,-1]]-8192).tolist())
 b=cells(y,k,grid);q=beat(b,b,True).mean(1)
 assert b.shape==(12,16,3501)
 for i in range(12):
  for j in range(16):
   z=y[i,j,k[i,j]-1:k[i,j]+2].sum()
   assert z==b[i,j,mid]
   if j==0:
    raw=np.array([y[i,j,k[i,j]+f-1:k[i,j]+f+2].sum()for f in grid])
    assert np.array_equal(b[i,j],raw)
  print('scan',i+45,h[i]['source_name'],round(q[i,mid],6),'rank',int((q[i]>=q[i,mid]).sum()))
 describe('primary',q)
 bad=clocks(y,k,b)
 print('primary pass',bool(judge(q)[2][mid]and bad<=4))
 for size in [6,3]:
  for i in range(0,12,size):describe(f'group {45+i} to {45+i+size-1}',q[i:i+size])
 for w in [1,5]:
  a=cells(y,k,grid,w);describe(f'width {w}',beat(a,a,True).mean(1))
 for shift in [-1,1]:
  a=cells(y,k+shift,grid);describe(f'shift {shift}',beat(a,a,True).mean(1))
 for j in range(12):describe(f'omitting {45+j}',np.delete(q,j,axis=0))
 calibrate(b,y,q)
 replacement(y,k,b,u)
if __name__=='__main__':main()
