from concurrent.futures import ProcessPoolExecutor
from header import *
def records():
 p=Path('times.json')
 if not p.exists():
  r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params={'target':'%','telescopes':'gbt','time-start':57514.47,'time-end':57514.498,'limit':500},timeout=60)
  r.raise_for_status();d=r.json();assert d['result']=='success';p.write_text(json.dumps(d,indent=1))
 a=sorted([r for r in json.loads(p.read_text())['data'] if r['url'].endswith('0000.h5')],key=lambda r:r['mjd'])
 print([(r['id'],r['target'],r['url'].split('_')[-1]) for r in a],flush=True)
 assert len(a)==7 and a[6]["target"]=="HIP98192"
 a=a[:6]
 assert [r["id"] for r in a]==list(range(70381,70397,3))
 return a
def read(r):
 p=Path('../cache')/str(r['id'])
 f=File(r);f.block(0,65536)
 with h5py.File(f,'r')as h:
  d=h['data'];a=d.attrs
  assert a['fch1']==1926.26953125 and a['foff']==-2.835503418452676e-6
  assert d.shape==(16,1,318230528)
  ctr=150881280
  q=d[:,0,ctr-24576:ctr+24576]
  np.save(str(p),q)
  m={k:(v.decode() if isinstance(v,bytes)else v.tolist()if hasattr(v,'tolist')else v)for k,v in a.items()}
  Path(str(p)+'.json').write_text(json.dumps(dict(id=r['id'],header=m,shape=d.shape,reads=f.log,sha=hashlib.sha256(q.tobytes()).hexdigest()),indent=1))
 print(r['id'],len(f.log),sum(x[1]for x in f.log),flush=True)
if __name__=='__main__':
 a=records()
 with ProcessPoolExecutor(6)as pool:list(pool.map(read,a))
