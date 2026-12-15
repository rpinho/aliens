import numpy as np, ctypes as ct, hashlib, struct, json, sys
from pathlib import Path
D=lambda x:hashlib.sha256(x).hexdigest()
lz=ct.CDLL('/opt/homebrew/lib/liblz4.dylib')
dec=lz.LZ4_decompress_safe
dec.argtypes=(ct.c_char_p,ct.c_void_p,ct.c_int,ct.c_int)
dec.restype=ct.c_int
def unshuffle(x):
    bits=np.unpackbits(np.frombuffer(x,'u1'),bitorder='little')
    return np.packbits(bits.reshape(32,-1).T,axis=1,bitorder='little').copy(order='C').view('<f4').ravel()
def controls():
    rng=np.random.default_rng(8099)
    for i in range(2048):
        original=rng.integers(0,256,size=(128,4),dtype='u1')
        coded=np.packbits(np.unpackbits(original,axis=1,bitorder='little').T,bitorder='little')
        assert unshuffle(coded).tobytes()==original.tobytes()
        coded[i%512]^=1
        assert unshuffle(coded).tobytes()!=original.tobytes()
    print('2048 shuffled and 2048 corrupt checked')
def decode(x):
    size,block=struct.unpack_from('>QI',x)
    assert (size,block)==(4194304,8192)
    first=70992297%1048576-8192; last=first+16384
    result=[];ptr=12
    for pos in range(0,size//4,block//4):
        n,=struct.unpack_from('>I',x,ptr);ptr+=4
        assert n<=size and ptr+n<=len(x)
        if pos+block//4>first and pos<last:
            raw=ct.create_string_buffer(block)
            assert dec(x[ptr:ptr+n],raw,n,block)==block
            result.append(unshuffle(raw.raw)[max(first-pos,0):last-pos])
        ptr+=n
    assert ptr==len(x)
    result=np.concatenate(result)
    assert result.size==16384
    return result
controls()
root=Path(sys.argv[1])
z=np.load(root/'deliver'/'snippet.npz',allow_pickle=False)['y']
manifest=json.loads(Path('frozen.json').read_text())
for row in Path('RECEIPT.txt').read_text().splitlines()[2:]:
    n=int(row.split()[0]);sha=row.split()[8];assert len(sha)==64
    paths=sorted((p for p in manifest if f'_{n:04d}.gpuspec.' in p and int(p.split('.')[-1])>100000),key=lambda p:int(p.split('.')[-2]))
    rows=[]
    for path in paths:
        raw=(root/'cache'/path).read_bytes()
        assert D(raw)==manifest[path]
        rows.append(decode(raw))
    a=np.stack(rows)
    ok=D(a.tobytes())==sha
    print(n,a.shape,ok,flush=True)
    assert ok
    if 33<=n<=38:
        idx=70989568-70992297+8192
        assert a[:,idx:idx+4096].tobytes()==z[n-33,:len(a)].tobytes()
