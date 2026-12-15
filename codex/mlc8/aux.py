"""Adverse source and selection checks, independent of the event strength."""
from analyze import *
def validate():
 t,y=data();q=read('headers');files={r['id']:r for r in read('times')['data']}
 total=0;hashes=set()
 for i,v in enumerate(q):
  k=v['id'];r=files[k];assert len(v['reads'])==35
  assert v['shape']==[16,1,318230528] and v['header']['nchans']==318230528
  assert '57543_' in r['url'] and r['url'].endswith('_%04d.gpuspec.0000.h5'%(i+27))
  for p,n,h in v['reads']:
   assert p>=0 and p+n<=r['size'] and n>0 and len(h)==64
   assert (k,p,n)not in hashes;hashes.add((k,p,n))
   if '--cache' in __import__('sys').argv:
    f=Path('../cache')/(r['url'].split('/')[-1]+'.%d.%d'%(p,n))
    assert f.stat().st_size==n and hashlib.sha256(f.read_bytes()).hexdigest()==h
   total+=n
 print(len(hashes),'range digests, source bytes',total)
if __name__=='__main__':validate()
