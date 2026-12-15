from core import *
from astropy.wcs import WCS
from astropy import log
import json,hashlib
log.setLevel('ERROR')
A=match();ids=sorted(A)
G={r['source_id']:r for p in ['validation_gaia','target_reference']for r in read(p)}
obs=json.loads(Path('images.json').read_text())
headers=[];data=[];rows=[]
for i,q in enumerate(obs):
 p=Path('../raw')/q['file']
 if not p.exists():p=Path('../../ir_late/images')/q['file']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha']
 im,h=fits.getdata(p,header=True);w=WCS(h,naxis=2)
 assert h['BAND']==q['b']
 epoch=2016+(q['mjd']-57388.5)/365.25
 pix=w.all_world2pix([pos(G[k],epoch)for k in ids],0)
 for j,(x,y) in enumerate(np.rint(pix).astype(int)):
  if min(x,y,im.shape[1]-1-x,im.shape[0]-1-y)<5:continue
  rows.append((i,j,x,y,pix[j,0]-x,pix[j,1]-y))
  data.append(im[y-5:y+6,x-5:x+6])
print(len(data))
np.savez_compressed('stamps.npz',ids=ids,pieces=np.array(data,dtype='f4'),pix=rows)
