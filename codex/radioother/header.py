from pathlib import Path
import io,json,hashlib,requests,time
from concurrent.futures import ThreadPoolExecutor
import numpy as np,h5py,hdf5plugin
class File(io.RawIOBase):
 def __init__(self,r):
  self.r=r;self.size=r['size'];self.pos=0;self.h=requests.Session();self.chunks={};self.log=[]
  self.prefix=Path('../cache')/r['url'].split('/')[-1]
 def tell(self):return self.pos
 def seek(self,k,whence=0):
  self.pos=(0,self.pos,self.size)[whence]+k;return self.pos
 def block(self,p,n):
  assert 0<=p and n<8000000 and p+n<=self.size
  path=Path(str(self.prefix)+f'.{p}.{n}')
  if path.exists() and path.stat().st_size==n:data=path.read_bytes()
  else:
   for attempt in range(3):
    try:
     with self.h.get(self.r['url'],headers={'Range':f'bytes={p}-{p+n-1}','Accept-Encoding':'identity'},stream=True,timeout=(10,60))as res:
      assert res.status_code==206 and res.headers['Content-Range']==f'bytes {p}-{p+n-1}/{self.size}',(res.status_code,res.headers.get('Content-Range'))
      data=res.raw.read(n);assert len(data)==n;path.write_bytes(data)
     break
    except Exception:
     if attempt==2:raise
     time.sleep(1+attempt)
  self.log.append((p,n,hashlib.sha256(data).hexdigest()))
  self.chunks[p]=data
  return data
 def readinto(self,b):
  p=self.pos;n=len(b)
  for start,c in self.chunks.items():
   if p>=start and p+n<=start+len(c):data=c[p-start:p+n-start];break
  else:data=self.block(p,n)
  b[:]=data;self.pos+=n;return n
