"""Optional direct archive check. Read only selected HDF5 frequency chunks.
Requires requests, h5py, hdf5plugin and numpy. No change to source archive."""
import hashlib,json,io
from pathlib import Path
import numpy as np, h5py, hdf5plugin, requests
from urllib.parse import urlparse
archive={**json.loads(Path('archive.json').read_text()),**json.loads(Path('other.json').read_text())}
total=0
class ByteRanges(io.RawIOBase):
 def __init__(self,record):
  self.record=record
  self.url=record['url']
  assert urlparse(self.url).netloc=='bldata.berkeley.edu'
  assert self.url.startswith(('https://bldata.berkeley.edu/pipeline/AGBT17A_999_','https://bldata.berkeley.edu/pipeline/AGBT16B_999_'))
  self.size=record['size']
  self.pos=0
  self.h=requests.Session()
  self.chunks={}; self.log=[]
 def tell(self):return self.pos
 def seek(self,k,whence=0):
  self.pos=(0,self.pos,self.size)[whence]+k
  return self.pos
 def span(self,off,n):
  global total
  total+=n
  assert 0 < n < 7_000_000 and total <= 63_000_000 and off>=0
  end=off+n-1
  with self.h.get(self.url,headers={'Range':f'bytes={off}-{end}','Accept-Encoding':'identity'},timeout=45,stream=True) as r:
   assert r.status_code==206 and r.headers['Content-Range']==f'bytes {off}-{end}/{self.size}',(r.status_code,r.headers.get('Content-Range'),self.size)
   data=r.raw.read(n)
   assert len(data)==n
   self.log.append((off,n,hashlib.sha256(data).hexdigest()))
   return data
 def readinto(self,buf):
  n=len(buf);o=self.pos
  if n==0:return 0
  if n>=65536:buf[:]=self.span(o,n)
  else:
   key=o//65536*65536
   if key not in self.chunks:self.chunks[key]=self.span(key,min(self.size-key,131072))
   buf[:]=self.chunks[key][o-key:o-key+n]
  self.pos+=n
  return n
from concurrent.futures import ProcessPoolExecutor
import sys
def get(i):
 global total
 total=0
 key=str(i%100+100 if i>=100 else i)
 h=ByteRanges(archive[key])
 with h5py.File(h,'r') as f:
  d=f['data'];a=d.attrs
  df=float(a['foff'])*1e6
  f0=float(a['fch1'])*1e6
  j=round((1814546010-f0)/df)
  assert abs(float(a['tstart'])-archive[key]['mjd'])<2/86400
  assert d.shape[0]==16 and 3500<j<d.shape[2]-3500
  rows=list(range(16)) if 38<=i<=43 else list(range(0,16,3))
  if i>=100:rows=[0,5,10,15] if i<200 else [2,7,9,13]
  key=str(i)
  m=dict(first=f0,step=df,ts=float(a['tstart']),dt=float(a['tsamp']),ch=j,rows=rows,src=str(a['source_name']),ra=float(a['src_raj']),decl=float(a['src_dej']))
  p=Path('../raw')/f'{key}.npy'
  if not p.exists() or '--refresh' in sys.argv:
   dat=np.stack([d[jj,0,j-3500:j+3500] for jj in rows]); np.save(p,dat)
  m.update(transfer=total,log=h.log)
  Path('../raw',key+'.json').write_text(json.dumps(m))
  print(i,total,m['ts'],m['dt'],m['first'],m['step'],flush=True)
if __name__=='__main__':
 Path('../raw').mkdir(exist_ok=True)
 with ProcessPoolExecutor(3) as pool:list(pool.map(get,[int(a) for a in sys.argv[1:] if a.isdigit()] or sorted(map(int,archive))))
