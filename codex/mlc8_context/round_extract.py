from pathlib import Path
import numpy as np,hashlib,h5py,hdf5plugin,json,tempfile,sys
root=Path(sys.argv[1])
offsets=np.r_[0,np.arange(-8,9)[np.arange(-8,9)!=0]*100,np.arange(-9,10)[np.arange(-9,10)!=0]*10]
hk=np.rint((1725+offsets/1000-1926.26953125)/-2.835503418452676e-6).astype(int)
assert hk[0]==70981939
assert (hk.min()-4096)//1048576==(hk.max()+4096)//1048576==70992297//1048576
all_data=[]
for n in range(27,39):
    identity=72331+2*(n-27)
    meta=json.loads(Path(f'input/{identity}.json').read_text())
    catalog=json.loads((root/'deliver/times.json').read_text())
    rec=next(v for v in catalog['data'] if v['id']==identity)
    with tempfile.NamedTemporaryFile()as f:
        f.truncate(rec['size'])
        for p,l,sha in meta['reads']:
            b=(root/'cache'/(Path(rec['url']).name+f'.{p}.{l}')).read_bytes()
            assert len(b)==l and hashlib.sha256(b).hexdigest()==sha
            f.seek(p);f.write(b)
        f.flush()
        with h5py.File(f.name,'r') as h:
            z=h['data'];j0=70992297//1048576*1048576
            assert z.chunks==(1,1,1048576)
            chunk=z[:,0,j0:j0+1048576]
            f0=70992297-j0
            assert hashlib.sha256(chunk[:,f0-8192:f0+8192].tobytes()).hexdigest()==meta['sha']
            samples=np.stack([chunk[:,k-j0-4096:k-j0+4096] for k in hk])
            assert np.array_equal(samples[0],np.load('spectra.npy',mmap_mode='r',allow_pickle=False)[n-27,0])
            all_data.append(samples)
np.savez_compressed('round.npz',a=np.stack(all_data),offset=offsets,channel=hk)
