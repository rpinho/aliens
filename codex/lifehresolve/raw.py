from fetch import jobs,raw
import numpy as np,csv,hashlib
from astropy.wcs import WCS
from astropy.io import fits
from astropy import log
log.setLevel('ERROR')
def read(k):return list(csv.DictReader(open(k)))
def save(k,rows):
 if len(rows)==0:return
 with open(k+'.csv','w')as out:
  w=csv.DictWriter(out,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({j:'%.10g'%x if isinstance(x,(float,np.floating))else x for j,x in r.items()})
refs=read('validation_gaia.csv')+read('target_reference.csv')
def vec(k):return np.array([float(r[k]or 'nan')for r in refs])
ids=np.array([r['source_id']for r in refs]);ID=ids[-1];assert ID=='5628404318169472'
sky=np.stack([vec('ra'),vec('dec')],axis=1)
motion=np.stack([vec('pmra'),vec('pmdec')],axis=1)/1000
conv=3600*np.column_stack([np.cos(np.deg2rad(sky[:,1])),np.ones(len(sky))])
speed=np.linalg.norm(motion[-1]);axis=motion[-1]/speed
rot=np.column_stack([axis,[-axis[1],axis[0]]])
def extract():
 index={r['obs_id']+'.fits.gz':r for r in read('queries/field') if r['access_url'].endswith('.gz')}
 rows=[];frames=[];patch=[];heads=[]
 for name,url in jobs.items():
  if name.startswith('allsky')and name[7:14] not in ('991217n','000921s'):continue
  f=raw/name;im,h=fits.getdata(f,header=True)
  meta=index.get(name)
  if meta: assert abs(float(meta["s_ra"])-h["CRVAL1"])<.001 and abs(float(meta["s_dec"])-h["CRVAL2"])<.001
  if meta:date=float(meta['t_min']);band='K'+name[7:13]
  else:
   date=h['MJD-OBS'];band=name.split('_')[-1].split('.')[0]
   if 'SKYMAG'in h:del h['SKYMAG']
  tt=(date-57388.5)/365.25;w=WCS(h).celestial
  j=len(frames)
  frames.append(dict(file=name,url=url,band=band,mjd=date,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
  heads.append(w.to_header(relax=True).tostring())
  coords=sky+motion*tt/conv
  z=w.all_world2pix(coords,0)
  deriv=np.stack([(w.all_world2pix(coords+d/conv,0)-w.all_world2pix(coords-d/conv,0))/2 for d in ((1.,0.),(0.,1.))],axis=-1)
  for k,(u,v)in enumerate(np.rint(z).astype(int)):
   margin=min(u,v,im.shape[1]-1-u,im.shape[0]-1-v)
   if margin<6:continue
   rows.append([j,k,u,v,z[k,0]-u,z[k,1]-v,*deriv[k].ravel(),margin])
   patch.append(im[v-5:v+6,u-5:u+6])
 assert len(set(q["sha256"]for q in frames))==len(frames)
 save('frames',frames);np.savez_compressed('patch.npz',data=rows,im=np.array(patch,dtype='f4'),headers=np.array(heads,dtype='S'))
if __name__=='__main__':extract()
