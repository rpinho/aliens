import sys
import csv,json,hashlib
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy import log
log.setLevel('ERROR')
def read(s):return list(csv.DictReader(open(s+'.csv')))
def save(s,r):
 if not r:return
 with open(s+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=r[0],lineterminator='\n');w.writeheader()
  for q in r:w.writerow({j:'%.10g'%x if isinstance(x,(float,np.floating))else x for j,x in q.items()})
ID='5628404318169472'
G={q['source_id']:q for f in ['validation_gaia','target_reference'] for q in read(f)}
def get(stars,keys):return np.array([[float(G[k][t])for t in keys]for k in stars])
def motion(stars):return get(stars,['pmra','pmdec'])
def position(stars):return get(stars,['ra','dec'])
axis=motion([ID])[0];speed=np.linalg.norm(axis);axis/=speed;rot=np.stack([axis,[-axis[1],axis[0]]],axis=1)
assert abs(speed-104.31)<.01
def selected():
 keys=list(G);p=position(keys);out=[]
 for j,k in enumerate(keys):
  q=G[k]
  if not 10<=float(q['phot_g_mean_mag'])<=15.5:continue
  if np.linalg.norm(motion([k]))>200:continue
  coord=(p-p[j])*[np.cos(np.deg2rad(p[j,1])),1]*3600
  if np.sum(np.linalg.norm(coord,axis=1)<10)>1:continue
  out.append(k)
 assert ID in out
 return sorted(set(out)-{ID})
REF=selected()
epochs=read('neowise')
dates=np.r_[55223.2,55589.7,[float(q["mjd"])for q in epochs]]
t=(dates-57388.5)/365.25
sense=np.r_[0,0,[int(q["vid"])%2 for q in epochs]]
high=(t>1)&(t<5.5)
def fractional(b):
 F=np.array([float(q['W%d'%b])for q in epochs])
 return 1-F.min()/F
def tag(b,obj=False):return ('object' if obj else'field')+str(b)
def frames(b):
 early=[dict(r,sha=r['sha256'])for r in json.loads(Path('early.json').read_text())if r['date']=='2010-01'and b==2]
 return early+json.loads(Path(f'post{b}images.json').read_text())+json.loads(Path(f'images{b}.json').read_text())
def stamps(b,obj=False):
 name=tag(b,obj);keys=[ID]if obj else REF;pm=motion(keys);sky=position(keys)
 cos=np.cos(np.deg2rad(sky[:,1]));C=np.column_stack([cos,np.ones(len(sky))])*3.6e6
 rows=[];stamps=[];headers=[]
 for i,r in enumerate(frames(b)):
  p=next(folder/r['file']for folder in [Path('../raw'),Path('../../lifehposition/raw'),Path('../../ir_late/images'),Path('../../lifehbridge/raw')]if (folder/r['file']).exists())
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha']
  im,h=fits.getdata(p,header=True)
  year=(r['mjd']-57388.5)/365.25
  j=np.argmin(abs(dates-r['mjd']));assert abs(dates[j]-r['mjd'])<12
  assert ((r['date'].endswith('08'))==bool(sense[j]))
  headers.append(h.tostring())
  w=WCS(h,naxis=2);pos=sky+year*pm/C
  P=w.all_world2pix(pos,0)
  # local actual inverse WCS derivative in each detector coordinate
  J=np.stack([(w.all_world2pix(pos+v/C,0)-w.all_world2pix(pos-v/C,0))/200 for v in [[100,0],[0,100]]],axis=-1)
  for k,(x,y)in enumerate(np.rint(P).astype(int)):
   if min(x,y,im.shape[1]-1-x,im.shape[0]-1-y)<5:continue
   rows.append([i,j,k,x,y,P[k,0]-x,P[k,1]-y,*J[k].ravel()])
   stamps.append(im[y-5:y+6,x-5:x+6])
 print(name,len(rows),flush=True)
 np.savez_compressed(name+'.npz',ids=keys,pix=rows,im=np.array(stamps,dtype='f4'),headers=np.array(headers,dtype='S'))
