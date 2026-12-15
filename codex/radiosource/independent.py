from common import *
from census import valid,grid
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
 root=Path(sys.argv[1]);raw=np.load('full.npz')['tracks']
 rng=np.random.default_rng(10464)
 _,q,r,_=rawcenter()
 for i,name in [(26,'radioarc'),(33,'mlc8'),(47,'radionext'),(57,'radioarc')]:
  paths=sorted((p for p in (root/name/'cache').glob(f'*_{i:04d}.gpuspec.0000.h5.*')if int(p.suffix[1:])>100000),key=lambda path:int(path.name.split('.')[-2]))
  assert len(paths)==16
  y=np.stack([decode(p.read_bytes())for p in paths])
  dg=hashlib.sha256(y.tobytes()).hexdigest()
  assert dg==Path('extract.txt').read_text().splitlines()[i-26].split()[1]
  u=i-26;pos=rng.choice(np.flatnonzero(valid),4096,replace=False)
  v=np.rint(q[u]+r[u]*x/DF).astype(int)
  z=y[:,low:high].astype(float)
  z-=np.median(z,axis=1,keepdims=True)
  z/=np.median(abs(z),axis=1,keepdims=True)*1.4826022185
  a=(z[np.arange(16)[:,None,None],v[:,None,None]-low+grid[pos][None,:,None]+np.arange(-1,2)]).sum((0,2))/np.sqrt(48)
  assert np.array_equal(a.astype('f4'),raw[u,pos])
  print(i,'full hash and 4096 direct apertures matched')
if __name__=='__main__':check()
