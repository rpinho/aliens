from pathlib import Path
import numpy as np,csv,json,hashlib,sys
from astropy.io import fits
from astropy.wcs import WCS
from scipy.spatial import cKDTree
def read(k):return list(csv.DictReader(open('archive/'+k+'.csv')))
def at(records,t):
 ra=np.array([float(r['ra'])for r in records]);dec=np.array([float(r['dec'])for r in records])
 pm=np.array([[float(r['pmra']),float(r['pmdec'])]for r in records])
 return np.stack([ra,dec],1)+pm*(t-2016)/3600000/np.stack([np.cos(np.radians(dec)),np.ones(len(dec))],1)
def field():
 g=read('gaias'); w=read('allwise')
 scale=np.array([.905,1])*3600
 gs=at(g,2010.16)*scale
 bright=cKDTree(gs)
 out=[]
 for r in w:
  if not(r['cc_flags']=='0000' and r['ext_flg']=='0' and r['nb']=='1' and 8<float(r['w1mpro'])<16 and float(r['w3snr'])>=5):continue
  p=np.array([float(r['ra']),float(r['dec'])])*scale
  d,i=bright.query(p,k=2)
  if d[0]>1 or d[1]<=1:continue
  z=g[i[0]]
  if float(z['ruwe'] or 9)>=1.4 or bright.query(gs[i[0]],k=2)[0][1]<6:continue
  out.append(dict(**z,designation=r['designation'],w1=r['w1mpro'],w3=r['w3mpro'],snr=r['w3snr']))
 out.sort(key=lambda r:r['source_id']!='2956570141274256512')
 assert out[0]['source_id']=='2956570141274256512' and len(set(r['source_id'] for r in out))==len(out)
 return out
def metadata():
 d={}
 for j,k in enumerate(['allsky_meta','3bandcryo_meta']):
  for r in read(k):
   v=r['scangrp']+'_'+r['scan_id']+'_'+r['frame_num'].zfill(3)
   d[v,int(r['band'])]=dict(**r,epoch=j)
 return d
def pack(base):
 src=field();meta=metadata();allrows=[];stamps=[];loc=[];jac=[]
 for item in json.load(open('raw.json')):
  b=item['b'];v=item['visit']
  assert v.count('_')==2
  r=meta[v,b]
  assert 'sha'in item
  path=base/item['file']
  assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha']
  h=fits.getheader(path)
  assert h['BAND']==b and abs(h['MJD_OBS']-float(r['mjd_obs']))<2e-6
  valid=int(r['qual_frame'])>=5 and int(r['qual_scan'])>0 and float(r['saa_sep'])>0 and float(r['moon_sep'])>20
  w=WCS(h)
  p=at(src,2000+(float(r['mjd_obs'])-51544.5)/365.25)
  xy=w.all_world2pix(p,0,quiet=True)
  scale=np.stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))],1)*3600
  J=np.stack([w.all_world2pix(p+u/scale,0,quiet=True)-xy for u in np.eye(2)],2)
  ii=np.rint(xy).astype(int)
  a=fits.getdata(path)
  patches=np.full((len(src),23,23),np.nan,np.float32)
  for i,(x,y) in enumerate(ii):
   if x<11 or y<11 or x>=a.shape[1]-11 or y>=a.shape[0]-11:continue
   im=a[y-11:y+12,x-11:x+12]
   if np.isfinite(im).mean()<.9:continue
   assert np.linalg.norm((w.all_pix2world(xy[i:i+1],0)[0]-p[i])*scale[i])<.005
   patches[i]=im
  loc.append(xy-ii+11);stamps.append(patches);jac.append(J)
  allrows.append(dict(visit=v,b=b,epoch=r['epoch'],mjd=r['mjd_obs'],valid=int(valid),target_valid=int(np.isfinite(patches[0]).all()),x=xy[0,0],y=xy[0,1],magzp=h['MAGZP']))
 for f,rs in [('sources.csv',src),('images.csv',allrows)]:
  with open(f,'w')as file:
   wr=csv.DictWriter(file,rs[0].keys(),lineterminator='\n');wr.writeheader();wr.writerows(rs)
 np.savez_compressed('stamps.npz',im=stamps,pos=loc,jac=jac)
if __name__=='__main__':pack(Path(sys.argv[1]))
