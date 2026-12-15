from pathlib import Path
import hashlib,h5py,hdf5plugin,json,numpy as np,tempfile,sys
root=Path(sys.argv[1])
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
            z=h['data']
            q=z[:,0,70992297-8192:70992297+8192]
            assert hashlib.sha256(q.tobytes()).hexdigest()==meta['sha']
            center=round((1725.-float(z.attrs['fch1']))/float(z.attrs['foff']))
            assert abs(1926269531.25-center*2.835503418452676-1725000000)<1.418
            ref=z[:,0,center-4096:center+4096]
            assert (ref[:,-(center+4096-70992297+8192):]==q[:,:center+4096-70992297+8192]).all()
            all_data.append([ref,q[:,4096:12288]])
np.save('spectra.npy',np.array(all_data),allow_pickle=False)
print('memo center',center)
