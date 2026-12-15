"""Neighbor frequency under the same Gaia-selected control cut with and without photometric compatibility."""
from audit import *
import fitsio
from pathlib import Path
from scipy.spatial import cKDTree
raw=Path('../raw/dr10')
def run():
 tab=[]
 for t,z in zip(table('targets')[:2],[.5996937,.6728531]):
  b=t['brick'];l=t['line']
  x=fitsio.read(raw/f'tractor-{b}.fits',lower=True)
  j=np.argmin(np.hypot(x['ra']-float(t['ra']),x['dec']-float(t['dec'])))
  xy=np.c_[x['bx'],x['by']].astype(float)
  d,idx=cKDTree(xy).query(xy,k=2)
  psf=(x['type']=='PSF')&(x['ref_id']>0)&(x['maskbits']==0)&(x['flux_r']<=x['flux_r'][j]*4)&(x['flux_r']>=x['flux_r'][j]/4)&(xy.min(axis=1)>=20)&(xy.max(axis=1)<3580)
  psf[j]=False
  for g in 'grz':psf&=(x['nobs_'+g]>0)&(x['flux_'+g]>0)&(x['flux_ivar_'+g]>0)
  fn=next(raw.glob('sweep-'+('010' if l=='8012.0' else '225')+'*fits'))
  pz=fitsio.read(fn,columns=['BRICKID','OBJID','Z_PHOT_L68_I','Z_PHOT_U68_I'],lower=True)
  rows=pz[pz['brickid']==x['brickid'][0]]
  detected=np.isin(x['objid'],rows['objid'][rows['z_phot_l68_i']>0])
  compatible=np.isin(x['objid'],rows['objid'][(rows['z_phot_l68_i']<=z)&(rows['z_phot_u68_i']>=z)])
  extended=np.isin(x['type'],['REX','EXP','DEV','SER'])
  for i in np.where(psf | (np.arange(len(x))==j))[0]:
   nearby=cKDTree(xy).query_ball_point(xy[i],r=3/.262)
   neighbors=[k for k in nearby if extended[k]]
   if not neighbors:continue
   for k in neighbors:
    tab.append(dict(line=l,is_case=int(i==j),psf_obj=x['objid'][i],neighbor=x['objid'][k],type=x['type'][k],sep=np.linalg.norm(xy[i]-xy[k])*.262,valid=int(detected[k]),compatible=int(compatible[k]),n_control=sum(psf)))
 save('nearby',tab)
if __name__=='__main__':run()
