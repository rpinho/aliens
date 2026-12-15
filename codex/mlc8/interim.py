from analyze import *
import pickletools,struct
from pathlib import Path
URL='https://raw.githubusercontent.com/PetchMa/ML_GBT_SETI/5f9c006a2960683969d9face28119af4d5b410b5/data_archive/top_8_data.pkl'
def extract():
 # Never unpickle external input. Inspect only a hash-pinned byte array and primitive header values.
 a=Path('../top_8_data.pkl').read_bytes()
 assert len(a)==12613542 and hashlib.sha256(a).hexdigest()=='7ac4c68c552f6806bdf6bea52d0512190dc79780abefb383b817829ae131fe72'
 ops=[(k.name,v,p)for k,v,p in pickletools.genops(a) if p>=11036979]
 assert ops[0][1]=='mlc8'
 y=[v for k,v,p in ops if k=='BYTEARRAY8']
 assert len(y)==1 and len(y[0])==1572864
 z=np.frombuffer(y[0],'<f4').reshape(6,16,4096)
 f=[v for k,v,p in ops if k=='BINFLOAT'][:2]
 assert np.allclose((1926.26953125-np.array(f))/(-df*1e-6),[70993664,70989568],rtol=0,atol=.0001)
 def header(name):
  return [struct.unpack('<d',ops[j+4][1])[0]for j,(k,v,p) in enumerate(ops)if v==name]
 t=np.array(header('tstart'))
 assert np.allclose(header('foff'),df*1e-6,atol=1e-12)and np.allclose(header('tsamp'),dt)
 t=(t-57543)*86400
 assert np.allclose(t,[8647,9023,9397,9782,10165,10527],atol=1e-3)
 np.savez_compressed('snippet.npz',y=z,t=t.round().astype(int))
def run():
 a=np.load('snippet.npz'); t=a['t']-8647;y=a['y']
 assert y.shape==(6,16,4096) and y.min()>0 and np.isfinite(y).all()
 k=70992297-70989568
 assert k==2729
 z=standard(y.astype(float))[:,:,k-1344:k+1344]
 v,b,r=search(z[::2]);f=b[:,0]*df
 on=t[::2]
 slope,err,same=fit(on,f,r[:,0]);g=f.mean()+slope*(t[:,None]+x-on.mean())
 d=shifts[abs(shifts)<=1024]
 out=dict(frequency=(grid+f).tolist(),rates=r[:,0].tolist(),peaks=v[:,0].tolist(),drift=float(slope),resid=float(err),fit=bool(same))
 for w in [3,1,5]:
  score,k,n,passed,scans=stats(ap(z[1::2],g[1::2],w,d=d))
  out[str(w)]=[score,k,n,passed,scans.tolist()]
 print(out)
 Path('interim.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':
 import sys
 if 'extract' in sys.argv:extract()
 run()
