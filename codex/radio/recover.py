"""Optional direct archive check. Read only 4x16 HDF5 frequency chunks.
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
  self.chunks={}
 def tell(self):return self.pos
 def seek(self,k,whence=0):
  self.pos=(0,self.pos,self.size)[whence]+k
  return self.pos
 def span(self,off,n):
  global total
  total+=n
  assert 0 < n < 7_000_000 and total <= 240_000_000 and off>=0
  end=off+n-1
  with self.h.get(self.url,headers={'Range':f'bytes={off}-{end}','Accept-Encoding':'identity'},timeout=45,stream=True) as r:
   assert r.status_code==206 and r.headers['Content-Range']==f'bytes {off}-{end}/{self.size}',(r.status_code,r.headers.get('Content-Range'),self.size)
   data=r.raw.read(n)
   assert len(data)==n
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
for i in [4,6,10,0]:
 out=Path(f'peaks-{i}.json')
 if out.exists():continue
 print('archive scan',i,flush=True)
 h=ByteRanges(archive[i])
 with h5py.File(h,'r') as file:
  d=file['data']
  df=d.attrs['foff']*1e6
  ref=d.attrs['fch1']*1e6
  j=round((1439067680-ref)/df)
  dt=d.attrs['tsamp']
  tstart=d.attrs['tstart']
  X=d[:,0,j-2000:j+2001]
  assert X.shape==(16,4001)
  # All channels within the extracted slice are used. No drift correction, no ON/OFF filter.
  out.write_text(json.dumps(dict(index=i,slice_sha256=hashlib.sha256(X.tobytes()).hexdigest(),
    shape=X.shape,reference_channel=j,tsamp_s=dt,start_mjd=tstart,foff_hz=df,fch1_hz=ref,
    offsets=(X.argmax(axis=1)-2000).tolist(),
    offsets_narrow=(X[:,1900:2101].argmax(axis=1)-100).tolist(),
    means=X.astype(float).mean(axis=1).tolist(),peak=X.max(axis=1).astype(float).tolist()),indent=2)+'\n')
  print('received',total,'bytes. Offsets',X.argmax(axis=1)-2000,flush=True)
 h.h.close()
