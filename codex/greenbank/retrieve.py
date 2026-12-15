"""Optional direct archive check. Read only 12x6 HDF5 frequency chunks.
Requires requests, h5py, hdf5plugin and numpy. No change to source archive."""
import hashlib,json,io
from pathlib import Path
import numpy as np, h5py, hdf5plugin, requests
from urllib.parse import urlparse
archive=json.loads(Path('archive.json').read_text())
total=0
class ByteRanges(io.RawIOBase):
 def __init__(self,record):
  self.record=record
  self.url=record['url']
  assert urlparse(self.url).netloc=='bldata.berkeley.edu'
  assert self.url.startswith('https://bldata.berkeley.edu/pipeline/AGBT16A_999_')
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
  assert 0 < n < 7_000_000 and total <= 30_000_000 and off>=0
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
# Range adapter adapted from the sibling Green Bank 1439 MHz study. No full files.
import concurrent.futures
ROWS=[0,3,6,9,12,15]
F0=1412483930.
def recover(i):
 global total
 total=0
 path=Path('../raw')/f'window{i}.npz'
 if path.exists():return
 h=ByteRanges(archive[i])
 with h5py.File(h,'r') as file:
  d=file['data']
  df=float(d.attrs['foff'])*1e6
  ref=float(d.attrs['fch1'])*1e6
  j=int(round((F0-ref)/df))
  dt=float(d.attrs['tsamp']);mjd=float(d.attrs['tstart'])
  assert d.shape[0]==16 and d.chunks[2]==2**20
  print('scan',i,'header',mjd,dt,ref,df,flush=True)
  x=np.stack([d[n,0,j-8000:j+8001] for n in ROWS])
  meta=dict(scan=i,mjd=mjd,dt=dt,df=df,fch1_hz=ref,channel=j,rows=ROWS,mid=ref+j*df,bytes=total)
 np.savez_compressed(path,x=x,meta=json.dumps(meta),ranges=json.dumps(h.log))
 print('scan',i,'bytes',total,flush=True)
if __name__=='__main__':
 Path('../raw').mkdir(exist_ok=True)
 with concurrent.futures.ProcessPoolExecutor(4) as pool:
  futures=[pool.submit(recover,i) for i in [0,2,4,6,1,3,5,8,10,7,9,11]]
  for job in concurrent.futures.as_completed(futures):
   if job.exception():print('failed',repr(job.exception()),flush=True)
