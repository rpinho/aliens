from pack import *
from scipy.ndimage import center_of_mass
import concurrent.futures
def project(p):
 with fits.open(p)as f:
  a=f['CAT'].data;h=f['SCI'].header
  if h['WCSERR']!=0:return
  img=f['SCI'].data.astype(float)
  bad=f['BPM'].data!=0
  pos,ids,g,scale=stars()
  raw=np.stack([a['ra'],a['dec']],1)
  d,j=cKDTree(raw*scale).query(pos*scale)
  use=(d<1.5)&(a['flag'][j]==0)&(a['peak'][j]<h['SATURATE']*.90)&np.array([float(r['phot_g_mean_mag'])<14.5 for r in g])
  use&=(a['x'][j]>23)&(a['x'][j]<img.shape[1]-23)&(a['y'][j]>23)&(a['y'][j]<img.shape[0]-23)
  k=np.flatnonzero(use)
  x0=np.round(a['x'][j[k]]-1).astype(int)
  y0=np.round(a['y'][j[k]]-1).astype(int)
  y,x=np.mgrid[-21:22,-21:22]
  w=img[y+y0[:,None,None],x+x0[:,None,None]]
  m=bad[y+y0[:,None,None],x+x0[:,None,None]]|~np.isfinite(w)
  sky=(np.hypot(x,y)>14)&(np.hypot(x,y)<20)
  b=np.nanmedian(np.where(sky&~m,w,np.nan),axis=(1,2))
  w=w-b[:,None,None]
  w[m]=0
  core=w*(np.hypot(x,y)<=5)
  cx=(core*x).sum((1,2))/core.sum((1,2))
  cy=(core*y).sum((1,2))/core.sum((1,2))
  r=np.hypot(x-cx[:,None,None],y-cy[:,None,None])
  out=np.full((len(g),5),np.nan)
  for n,radius in enumerate((7.,10.)):
   wt=np.clip(radius+.5-r,0,1)
   flux=(w*wt).sum((1,2))
   valid=(np.hypot(cx,cy)<2)&(flux>0)&~((wt>0)&m).any((1,2))
   out[k[valid],n]=flux[valid]
  out[k,2:]=np.stack([b,cx,cy],axis=1)
  return str(p.name.split('.')[0]),out
if __name__=='__main__':
 base=Path(sys.argv[1])
 paths=[base/(str(r['id'])+'.fits.fz')for r in json.load(open('hist_dl.json')) if 'sha'in r]
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  results=list(pool.map(project,paths))
 np.savez_compressed('ccd.npz',**{key:value for key,value in [r for r in results if r is not None]})
