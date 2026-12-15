from pathlib import Path
import struct,json,csv,hashlib
def parse(data):
 pos=0
 def get(kind):
  nonlocal pos
  v=struct.unpack_from('<'+kind,data,pos)[0];pos+=struct.calcsize('<'+kind);return v
 def text():
  n=get('i');assert 0<n<512
  return get(str(n)+'s').decode('ascii')
 assert text()=='HEADER_START'
 h={}
 while True:
  k=text()
  if k=='HEADER_END':break
  assert k not in h
  if k in 'machine_id telescope_id data_type nchans nbits nifs nbeams ibeam barycentric pulsarcentric'.split():h[k]=get('i')
  elif k in 'fch1 foff src_raj src_dej az_start za_start tstart tsamp'.split():h[k]=get('d')
  elif k in ('source_name','rawdatafile'):h[k]=text()
  else:raise ValueError(k)
 h['offset']=pos
 for k in ('foff','fch1','tsamp','tstart','nchans'):
  tag=struct.pack('<i',len(k))+k.encode()
  assert data[:pos].count(tag)==1
  t=data.index(tag)+len(tag)
  assert h[k]==struct.unpack_from('<i' if k=='nchans' else '<d',data,t)[0]
 return h
def read(q):
 r=json.loads(q.read_text())
 if 'failed'in r:return r
 if 'fil'in r:
  data=bytes.fromhex(r['fil']);assert hashlib.sha256(data).hexdigest()==r['reads'][0][2]
  h=parse(data);r['header']=h
  b=h['nchans']*h['nifs']*h['nbits']//8
  assert (r['size']-h['offset'])%b==0
  h['rows']=(r['size']-h['offset'])//b
  assert h['source_name'].upper()==r['target'].upper()
 else:
  h=r['header']
  assert r['shape'][-1]==h['nchans']
  h['rows']=r['shape'][0]
 return r
def inside(h,f):
 a=h['fch1'];b=a+(h['nchans']-1)*h['foff']
 answer=min(a,b)<=f<=max(a,b)
 i=(f-a)/h['foff']
 assert answer==(0<=i<=h['nchans']-1) or abs(i)<1e-6 or abs(i-h['nchans']+1)<1e-6
 return answer
if __name__=='__main__':
 for p in sorted(Path('records').glob('*.json')):
  r=read(p)
  if 'fil'in r:
   h=r['header']
   print(r['target'],r['id'],round(h['tstart'],6),h['rows'],h['fch1'],h['foff'],round(h['foff']*h['nchans']+h['fch1'],2),round(h['tsamp'],3))
