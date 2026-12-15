from forecast import *
import sys
sys.path.insert(0,str(old.resolve()))
import method as m
assert m.df==df and m.dt==dt
def read():
 h=json.loads(Path('headers.json').read_text())
 assert [r['id'] for r in h]==list(range(72367,72390,2))
 y=np.load('window.npz')['y']
 assert y.shape==(12,16,16384) and np.isfinite(y).all() and (y>0).all()
 for row,data in zip(h,y):
  assert hashlib.sha256(data.tobytes()).hexdigest()==row['sha']
  v=row['header']
  assert v['tsamp']==dt and v['foff']==df/1e6 and v['fch1']==1926.26953125
  assert len(row['reads'])>=16
 z=m.standard(y.astype(float))
 times=mid(h)
 cat=json.loads(Path('times.json').read_text())['data']
 diff=(times-np.array([next(q['mjd']for q in cat if q['id']==i['id'])for i in h]))*86400.
 print('catalog variation seconds',np.round(diff,7))
 print('reads and bytes',sum(len(k['reads'])for k in h),sum(r[1]for k in h for r in k['reads']))
 return z,tracks(times)
def controls(z,k):
 rng=np.random.default_rng(753)
 j=np.rint(k).astype(int)+8192
 rot=np.roll(j,8,axis=1)
 assert np.min(abs(rot-j))>=3
 def sum_at(base):
  q=base[:,:,None]+np.arange(-6100,6101)
  return sum(z[np.arange(6)[:,None,None],np.arange(16)[None,:,None],q+d] for d in [-1,0,1]).sum(1)
 X,Y=sum_at(j),sum_at(rot)
 offsets=rng.choice(np.r_[np.arange(-6000,-31),np.arange(32,6001)],4096,replace=False)
 def evaluate(X,offsets,amp=0):
  ref=X[:,6100+m.shifts[1:]]
  y=X[np.arange(6)[:,None],6100+offsets]+16*amp
  med=np.median(ref,axis=1)
  b=ref.sum(axis=0);mad=np.median(abs(b-np.median(b)))
  scores=(y.sum(0)-np.median(b))/(1.4826022185*mad)
  rank=len(b)-np.searchsorted(np.sort(b),y.sum(0),side='left')
  return int(((scores>4)&(rank<=15)&((y>med[:,None]).sum(0)>=4)).sum())
 print('4096 translated, injected +2, disjoint rotated, independent shifts',evaluate(X,offsets),evaluate(X,offsets,2),evaluate(Y,offsets),evaluate(X,np.array([rng.permutation(offsets)for _ in range(6)])))
 assert evaluate(X,offsets,2)>=4000
 # Check analytical power injection against data modification, without touching frozen reference distribution.
 for a in [-4100,-55,0,234,5678]:
  trial=z.copy()
  trial[np.arange(6)[:,None],np.arange(16)[None,:],j+a]+=2
  for b,u in [(j,X[:,6100+a]+32),(rot,Y[:,6100+a])]:
   actual=m.ap(trial,(b+a-8192)*df,d=np.array([0]))[:,0]
   assert np.allclose(u,actual)
def analyze():
 z,t=read()
 for sl in [slice(0,6),slice(6,12)]:
  print('block',sl.start+45,sl.stop+44)
  controls(z[sl],t['primary'][sl])
  for name,k in t.items():
   for w in ([3,1,5]if name=='primary'else [3]):
    q=m.ap(z[sl],k[sl]*df,width=w)
    score,rank,n,passed,ind=m.stats(q)
    print(name,w,round(score,5),rank,n,passed,ind.round(4))
if __name__=='__main__':analyze()
