"""Follow-up empirical source subtraction. Rank the maximum at 0.7--1.9 arcsec."""
from measure import *
from scipy.ndimage import map_coordinates,gaussian_filter
def run():
 ans=[];sample=[]
 for b in ['r','g','i1','i2','u']:
  e,n,y,e0,n0=align(b)
  u,v=np.meshgrid(np.arange(-30,31)*.1,np.arange(-30,31)*.1)
  # Aligned images sampled on a 0.1 arcsec grid, north up, east right in arrays
  imgs=np.stack([map_coordinates(z,[(v-nj[0,0])/.2,(ej[0,0]-u)/.2],order=3) for z,ej,nj in zip(y,e,n)])
  core=np.exp(-.5*(u**2+v**2)/.30**2)
  norm=(imgs*core).sum(axis=(1,2))
  imgs=imgs/norm[:,None,None]
  rr=np.hypot(u,v)
  use=(rr>=.7)&(rr<=1.9)
  near=(np.hypot(u-.184,v-1.25)<.5)
  rows=[]
  for j,img in enumerate(imgs):
   sel=(np.arange(len(imgs))!=j)&(np.arange(len(imgs))!=0)
   psf=np.median(imgs[sel],axis=0)
   # support local sky, template amplitude and first-order astrometric terms
   gx,gy=np.gradient(psf)
   A=np.stack([psf,gx,gy,np.ones_like(psf)],axis=2)
   ok=(rr<=.55)|(rr>=2.2)
   param=np.linalg.lstsq(A[ok],img[ok],rcond=None)[0]
   res=img-A@param
   smooth=gaussian_filter(res,2.5,mode='constant')/gaussian_filter(psf,2.5)[30,30]
   i=np.unravel_index(np.where(use,smooth,-np.inf).argmax(),smooth.shape)
   row=dict(band=b,row=j,max_smooth=smooth[i],east=u[i],north=v[i],distance_to_prediction=np.hypot(u[i]-.184,v[i]-1.25),mean_near=np.mean(smooth[near]))
   rows.append(row);sample.append(row)
  x=rows[0];c=rows[1:]
  ans.append(dict(**x,max_control=max(q['max_smooth'] for q in c),n_max_ge=sum(q['max_smooth']>=x['max_smooth'] for q in c),n_near_ge=sum(q['mean_near']>=x['mean_near'] for q in c)))
 save('residual',ans);save('residual_controls',sample)
if __name__=='__main__':run()
