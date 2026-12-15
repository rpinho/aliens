from pathlib import Path
import numpy as np, hashlib, json, sys, tempfile, h5py, hdf5plugin
from decimal import Decimal
D=lambda b:hashlib.sha256(b).hexdigest()
def offsets(a,b,k):
    return [s for s in (0,-1,1) if np.array_equal(a[k+s:k+s+b.size].view('u4'), b.view('u4'))],np.array_equal(a[k:k+b.size][::-1].view('u4'),b.view('u4'))
def controls():
    rng=np.random.default_rng(83623)
    for i in range(2048):
        a=rng.integers(0,2**21,size=512).astype('<f4')
        k=rng.integers(1,380);b=rng.random(128,dtype=np.float32)
        a[k:k+128]=b
        assert offsets(a,b,k)==([0],False)
        assert offsets(a,b[::-1],k)==([],True)
        assert offsets(a,rng.permutation(b),k)==([],False)
        assert offsets(a,rng.random(128,dtype=np.float32),k)==([],False)
        s=[-1,1][i%2]
        assert offsets(a,b,k+s)==([-s],False)
        a.view('u4')[k+i%128]^=1
        assert offsets(a,b,k)==([],False)
    print('2048 each inserted, reversed, permuted, independent, misregistered and corrupt OK',flush=True)
def examine(r,n,paths,c,meta,z):
    stamp=int(r['url'].split('57543_')[1][:5]);target=r['target']
    assert r['url'].endswith(f'_{target}_{n:04d}.gpuspec.0000.h5')
    assert (target=='HIP62207')==(n in (33,35,37))
    assert r['id']==72331+2*(n-27)
    ranges={}
    with tempfile.NamedTemporaryFile() as f:
        f.truncate(r['size'])
        for p in paths:
            addr,length=map(int,p.name.split('.')[-2:])
            b=p.read_bytes()
            assert len(b)==length and addr+length<=r['size'] and addr not in ranges
            ranges[addr]=(length,D(b));f.seek(addr);f.write(b)
        f.flush()
        if meta:
            assert {o:(l,x) for o,l,x in meta['reads']}==ranges and meta['id']==r['id']
        with h5py.File(f.name,'r')as h:
            d=h['data'];a=d.attrs
            assert a['source_name']==target and abs(15*a['src_raj']-r['ra'])<1e-6 and abs(a['src_dej']-r['decl'])<1e-6
            assert abs((a['tstart']-57543)*86400-stamp)<.001 and a['tsamp']==17.986224128
            lag=round((a['tstart']-r['mjd'])*86400,4)
            assert lag in (0.,1.)
            assert d.shape==(16,1,318230528) and d.chunks==(1,1,1048576) and d.dtype==np.dtype('<f4')
            assert a['nchans']==d.shape[2] and a['nifs']==1 and a['nbits']==32 and a['foff']<0
            ctr=round((Decimal('1724.970630')-Decimal(str(a['fch1'])))/Decimal(str(a['foff'])))
            assert ctr==70992297
            if meta:
                for field in ('source_name','src_raj','src_dej','fch1','foff','tsamp','tstart','nchans','nifs','nbits'):
                    assert meta['header'][field]==a[field]
                assert tuple(meta['shape'])==d.shape
            if 33<=n<=38:assert stamp==z['t'][n-33]
            rows=[];same=[];alt=[];skip=[]
            for i in range(16):
                try: y=d[i,0,ctr-8192:ctr+8192]
                except (ValueError,OSError,RuntimeError):
                    if meta:raise
                    skip.append(i);continue
                assert y.size==16384 and np.isfinite(y).all() and y.min()>0
                rows.append(y)
                if 33<=n<=38:
                    s,rev=offsets(y,z['y'][n-33,i],70989568-(ctr-8192))
                    if 0 in s:same.append(i)
                    if rev or len(s)>int(0 in s):alt.append(i)
            if meta:
                y=np.stack(rows)
                assert y.tobytes()==np.load(c/f"{r['id']}.npy",allow_pickle=False).tobytes()
                assert D(y.tobytes())==meta['sha']
            if 33<=n<=38: assert len(same)==len(rows) and not alt
            assert len(rows)+len(skip)==16
            if meta: assert len(rows)==16
            print(n,target,stamp,lag,len(rows),len(same),len(alt),'complete' if meta else 'partial',D(np.array(rows).tobytes()),skip,flush=True)
if __name__=='__main__':
    assert __debug__
    controls()
    base=Path(sys.argv[1]); c=base/'cache';v=base/'deliver'
    for row in Path('SHA').read_text().splitlines():
        h,p=row.split()
        assert D((v/Path(p).name).read_bytes())==h
    z=np.load(v/'snippet.npz',allow_pickle=False)
    records={r['id']:r for r in json.loads((v/'times.json').read_text())['data']}
    snapshot=[]
    frozen=json.loads(Path('frozen.json').read_text()) if '--live' not in sys.argv else {}
    for name,digest in frozen.items():
        assert D((c/name).read_bytes())==digest

    for n in range(27,45):
        r=records[72331+2*(n-27)]
        m=c/f"{r['id']}.json"
        meta=json.loads(m.read_text()) if (not frozen or m.name in frozen) and m.is_file() and m.stat().st_size else None
        paths=[p for p in sorted(c.glob(Path(r['url']).name+'.*')) if (not frozen or p.name in frozen) and p.stat().st_size==int(p.name.split('.')[-1])]
        if paths:snapshot.append((r,n,paths,c,meta,z))
    print('scan source seconds lag_MJD rows same alternative completeness sha256 missing')
    for args in snapshot:examine(*args)
