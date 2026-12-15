import csv,random,subprocess,numpy as np,concurrent.futures as cf
from pathlib import Path
def sum32(buf):
    return int(np.frombuffer(buf,dtype='>u4').sum(dtype=np.uint64))
def fold(t):
    while t>0xffffffff:t=(t&0xffffffff)+(t>>32)
    return t
def walk(item):
    seed,path=item
    rng=random.Random(seed+8829)
    data=memoryview(subprocess.check_output(['gzip','-dc',str(path)]))
    ntest=0
    ofs=0
    for k in range(4):
        i=ofs;keys={}
        while i<len(data):
            rec=bytes(data[i:i+80]);i+=80
            if rec[:8]==b'END     ':break
            if rec[8:10]==b'= ':keys[rec[:8].strip()]=rec[10:30].strip()
        else:raise ValueError(path)
        i=(i+2879)//2880*2880
        if k==0:
            assert keys[b'SIMPLE']==b'T'and keys[b'NAXIS']==b'0'
            extent=0
        else:
            assert keys[b'XTENSION'].startswith(b"'IMAGE")and keys[b'BITPIX']==b'-32'
            assert keys[b'NAXIS']==b'2'and keys[b'NAXIS1']==b'1024'and keys[b'NAXIS2']==b'512'
            extent=(4*1024*512+2879)//2880*2880
        end=i+extent
        assert end<=len(data)
        hdu=data[ofs:end]
        s=sum32(hdu)
        assert fold(s)==0xffffffff
        for _ in range(20):
            start=2880*rng.randrange(len(hdu)//2880)
            b=bytearray(hdu[start:start+2880]);a=s-sum32(b)
            j=rng.randrange(2880); bit=1<<rng.randrange(8)
            b[j]^=bit
            assert fold(a+sum32(b))!=0xffffffff
            b[j]^=bit
            assert fold(a+sum32(b))==0xffffffff
            ntest+=1
        ofs=end
    assert ofs==len(data)
    return ntest
paths=sorted(Path('../raw').glob('*.fits.Z'))
assert len(paths)==62
with cf.ThreadPoolExecutor(3)as pool:
    print(sum(pool.map(walk,enumerate(paths))),'independent HDU bit flips rejected and restored controls passed')
