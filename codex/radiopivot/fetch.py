from concurrent.futures import ProcessPoolExecutor
from header import *
from catalog import rows as candidates
a=candidates[1:7]+candidates[13:19]
def records():
 assert [r["id"]for r in a]==list(range(70363,70379,3))+list(range(70399,70415,3))
 return a
def read(r):
 p=Path('../cache')/str(r['id'])
 if p.with_suffix('.json').exists():return
 f=File(r);f.block(0,65536)
 with h5py.File(f,'r')as h:
  d=h['data'];a=d.attrs
  assert a['fch1']==1926.26953125 and a['foff']==-2.835503418452676e-6
  assert d.shape==(16,1,318230528)
  ctr=150881280
  q=d[:,0,ctr-16384:ctr+16384]
  np.save(str(p),q)
  m={k:(v.decode() if isinstance(v,bytes)else v.tolist()if hasattr(v,'tolist')else v)for k,v in a.items()}
  Path(str(p)+'.json').write_text(json.dumps(dict(id=r['id'],header=m,shape=d.shape,reads=f.log,sha=hashlib.sha256(q.tobytes()).hexdigest()),indent=1))
 print(r['id'],len(f.log),sum(x[1]for x in f.log),flush=True)
if __name__=='__main__':
 a=records()
 with ProcessPoolExecutor(6)as pool:list(pool.map(read,a))
