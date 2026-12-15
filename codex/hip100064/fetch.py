from header import *
from concurrent.futures import ProcessPoolExecutor
a=json.loads(Path('archive.json').read_text())
d=json.loads(Path('headers.json').read_text())
def run(i):
 p=Path('../cache')/f'{i}.npz'
 if p.exists():return
 f=File(a[i]);f.block(0,65536)
 with h5py.File(f,'r')as h:
  ds=h['data'];b=ds.attrs;c=d[i]['channel']
  assert b['foff']*1e6==d[i]['df'] and b['tstart']==d[i]['mjd']
  assert b['tsamp']==d[i]['dt'] and b['fch1']*1e6==d[i]['fch1_hz']
  name=b['source_name'];name=name.decode()if isinstance(name,bytes)else name
  assert name==a[i]['target']
  x=ds[:,0,c-8000:c+8001]
 np.savez_compressed(p,data=x,reads=json.dumps(f.log))
 print(i,x.shape,len(f.log),sum(v[1]for v in f.log),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(6)as pool:list(pool.map(run,range(6)))
