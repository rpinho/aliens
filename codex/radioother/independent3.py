from measure import *
import sys
import ctypes as ct,struct,json
lz=ct.CDLL('/opt/homebrew/lib/liblz4.dylib')
dec=lz.LZ4_decompress_safe
dec.argtypes=(ct.c_char_p,ct.c_void_p,ct.c_int,ct.c_int);dec.restype=ct.c_int
def decode(b):
 size,block=struct.unpack_from('>QI',b)
 assert size==4194304 and block==8192
 cur=12;parts=[]
 for _ in range(size//block):
  n,=struct.unpack_from('>I',b,cur);cur+=4
  buf=ct.create_string_buffer(block)
  assert dec(b[cur:cur+n],buf,n,block)==block
  parts.append(buf.raw);cur+=n
 assert cur==len(b)
 seq=np.frombuffer(b''.join(parts),'u1')
 bits=np.unpackbits(seq,bitorder='little').reshape(-1,32,2048).transpose(0,2,1)
 return np.packbits(bits,axis=-1,bitorder='little').copy(order='C').view('<f4').ravel()

def check():
 cache=Path(sys.argv[1]);y=np.load('window3.npz')['y']
 catalog={a['id']:a for a in json.loads(Path('catalog.json').read_text())['data']}
 h=json.loads(Path('headers3.json').read_text())
 for i,scan in enumerate(h):
  paths=[]
  for p,n,dig in sorted(scan['reads']):
   path=cache/(catalog[scan['id']]['url'].split('/')[-1]+f'.{p}.{n}')
   assert n==path.stat().st_size and hashlib.sha256(path.read_bytes()).hexdigest()==dig
   if n>100000:paths.append(path)
  assert len(paths)==16
  j=181197313%1048576
  direct=np.stack([decode(path.read_bytes())[j-8192:j+8192].copy()for path in paths])
  assert np.array_equal(direct,y[i])
  print(scan['id'],scan['sha'],'verified')
if __name__=='__main__':check()
