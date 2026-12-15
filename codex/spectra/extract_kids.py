from pathlib import Path
from astropy.io import fits
from astropy.wcs import WCS
from scipy.spatial import cKDTree
import csv,numpy as np
raw=Path('../raw')
def save(name,rows):
 with open(name+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows)
def run():
 with fits.open(raw/'tractor-2258p002.fits') as h:
  x=h[1].data
  j,=np.where(x['OBJID']==3971)[0];q,=np.where(x['OBJID']==3973)[0]
  coord=np.c_[x['RA'],x['DEC']]
  sep=cKDTree(coord).query(coord,k=2)[0][:,1]*3600
  ok=(x['REF_ID']>0)&(x['TYPE']=='PSF')&(x['MASKBITS']==0)&(sep>4)&(x['FLUX_R']>x['FLUX_R'][j]/4)&(x['FLUX_R']<x['FLUX_R'][j]*4)
  obs={};m=[]
  for b in ['u','g','r','i1','i2']:
   f=fits.open(raw/('img'+b))[0]
   h=f.header;w=WCS(h)
   pos=w.all_world2pix(coord,0)
   ok&=(np.min(pos,axis=1)>24)&(np.max(pos,axis=1)<2675)
   assert abs(h['CD1_1']+.2/3600)<1e-9 and abs(h['CD2_2']-.2/3600)<1e-9
   m.append(dict(band=b,date=h['DATE-OBS'],fwhm=h['PSF_FWHM'],filter=h['FILTER'],maglim=h['ABMAGLIM'],east=(pos[j,0]-pos[q,0])*.2,north=(pos[q,1]-pos[j,1])*.2))
   obs[b]=(pos,f.data)
  sel=np.r_[j,np.where(ok)[0]]
  out={};sample=[]
  for i in sel:
   sample.append(dict(obj=x['OBJID'][i],ra=x['RA'][i],dec=x['DEC'][i],sep=sep[i],r=x['FLUX_R'][i],g=x['FLUX_G'][i]))
  for b,(pos,im) in obs.items():
   xy=np.rint(pos[sel]).astype(int)
   out[b]=np.stack([im[v-20:v+21,u-20:u+21] for u,v in xy]).astype('f4')
   out[b+'xy']=pos[sel]-xy
   print(b,len(xy),np.nanmin(out[b][0]),np.nanmax(out[b][0]),np.median(out[b][0]),np.isfinite(out[b]).all())
  np.savez_compressed('kids_stamps.npz',**out)
  save('sample',sample);save('epochs',m)
if __name__=='__main__':run()
