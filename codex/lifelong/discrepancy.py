from mapfield import *
import json,hashlib,sys
from scipy.signal import correlate
def pack(d):
 out={}
 for r in json.load(open('indiv.json')):
  if not r['sha']:continue
  p=Path(d)/f"e{r['i']}.fits"
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha']
  out.setdefault(r['sha'],p)
 for sha,p in out.items():
  Path(f'headers/returned_{sha[:8]}.hdr').write_text(fits.getheader(p).tostring())
 np.savez_compressed('returned.npz',**{sha[:8]:fits.getdata(p)for sha,p in out.items()})
def match():
 native=np.load('native.npz')
 out=[]
 for key,a in np.load('returned.npz').items():
  h=fits.Header.fromstring(Path(f'headers/returned_{key}.hdr').read_text())
  x,y=WCS(h).all_world2pix(78.4438324,-25.186575,0)
  found=[]
  for k in native.files:
   if not k.endswith('SCI'):continue
   z=native[k]
   m=correlate(a,z,mode='valid');j,i=np.unravel_index(m.argmax(),m.shape)
   if np.array_equal(a[j:j+67,i:i+67],z):found.append((k,i+33,j+33))
  print(key,'matched',found,'header WCS',round(float(x),3),round(float(y),3))
  req=[r['i'] for r in json.load(open('indiv.json'))if r['sha']and r['sha'].startswith(key)]
  print('requested',[(i,rows[i]['filter'])for i in req],h['FLTCAL'])
  assert len(found)==1
  assert rows[int(found[0][0][:-3])]['filter'][-1]==h['FLTCAL'].split('_')[3]
if __name__=='__main__':
 if len(sys.argv)>1:pack(sys.argv[1])
 match()
