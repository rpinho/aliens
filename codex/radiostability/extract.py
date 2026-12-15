from pathlib import Path
import numpy as np,hashlib,h5py,hdf5plugin,json,tempfile,sys
root=Path(sys.argv[1]); out=Path('local');out.mkdir(exist_ok=True)
meta=json.loads((root/'deliver/headers.json').read_text())
catalog=json.loads((root/'deliver/times.json').read_text())['data']
grid=['foff','fch1','nchans','tsamp','nbits','machine_id','telescope_id']
for i,m in enumerate(meta):
    assert m['id']==72331+i*2
    assert all(m['header'][k]==meta[0]['header'][k] for k in grid)
    rec=next(v for v in catalog if v['id']==m['id'])
    with tempfile.NamedTemporaryFile(dir='local')as f:
        f.truncate(rec['size'])
        for p,l,sha in m['reads']:
            b=(root/'cache'/(Path(rec['url']).name+f'.{p}.{l}')).read_bytes()
            assert len(b)==l and hashlib.sha256(b).hexdigest()==sha
            f.seek(p);f.write(b)
        f.flush()
        with h5py.File(f.name,'r') as h:
            z=h['data'];j0=70992297//1048576*1048576
            assert z.chunks==(1,1,1048576)
            chunk=z[:,0,j0:j0+1048576]
            f0=70992297-j0
            assert hashlib.sha256(chunk[:,f0-8192:f0+8192].tobytes()).hexdigest()==m['sha']
            np.save(out/f'band{i+27}.npy',chunk[:,647000:653000])
            targets=[303703]+[737705+87500*k for k in [-8,-7,-6,-5,-4,-3,-2,1,2,3]]
            np.save(out/f'extra{i+27}.npy',np.stack([chunk[:,k-2048:k+2048] for k in targets]))
            v=chunk.sum(0,dtype='f8');np.save(out/f'{i+27}.npy',v)
            print(i+27,hashlib.sha256(v.tobytes()).hexdigest(),flush=True)
print({k:meta[0]['header'][k] for k in grid})
