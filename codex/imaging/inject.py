"""Add known companion profiles to isolated control images as a centroid sensitivity check."""
from audit import *
from scipy.signal import fftconvolve
from scipy.ndimage import map_coordinates
def template(q,b):
 # Exponential at origin, Gaussian coadd PSF. Subsample quarter-pixels.
 x,y=np.meshgrid(np.arange(-110,111)*.0655,np.arange(-110,111)*.0655)
 e1=float(q['e1']);e2=float(q['e2']);theta=np.arctan2(e2,e1)/2
 ba=(1-np.hypot(e1,e2))/(1+np.hypot(e1,e2))
 r=np.hypot((x*np.cos(theta)-y*np.sin(theta))/ba,x*np.sin(theta)+y*np.cos(theta))
 gal=np.exp(-1.67835*r/float(q['radius']))
 kern=np.exp(-4.*np.log(2)*(x*x+y*y)/float(q['psfsize_'+b])**2)
 return fftconvolve(gal/gal.sum(),kern/kern.sum(),mode='same')
def run():
 D=np.load('stamps10.npz')
 tests=[]
 for line in ['8012.0','8378.4']:
  sample=[q for q in table('sample10') if q['line']==line]
  src=[q for q in table('sources10') if q['line']==line and float(q['sep'])<3]
  dy,dx=np.indices((31,31))-15
  xy=np.array([-.262*(dx-np.array([float(q['x']) for q in sample])[:,None,None]),.262*(dy-np.array([float(q['y']) for q in sample])[:,None,None])])
  offsets={}
  for b in 'gz':
   im=D[line+b+'image'];iv=D[line+b+'invvar']
   im2=im.astype(float).copy()
   for q in src[1:]:
    t=template(q,b)
    img=map_coordinates(t,[(xy[1]-float(q['north']))/.0655+110,(xy[0]-float(q['east']))/.0655+110],order=1)*16.
    rel=float(q['flux_'+b])/float(src[0]['flux_'+b])
    im2+=img*rel*np.asarray([float(a[b]) for a in sample])[:,None,None]
   for s in [.55,.85,1.4]:
    offsets[b,s]=np.stack([centroids(a,iv,xy,s) for a in [im,im2]])
  for s in [.55,.85,1.4]:
   d=offsets['z',s]-offsets['g',s]
   dx=d-np.median(d[0,1:],axis=0)
   mag=np.linalg.norm(dx,axis=2)
   for k in [0,1]:
    tests.append(dict(line=line,weight=s,added=k,observed=mag[0,0],east=np.median(dx[k,1:,0]),north=np.median(dx[k,1:,1]),median=np.median(mag[k,1:]),p10=np.quantile(mag[k,1:],.1),p90=np.quantile(mag[k,1:],.9),n_ge=sum(mag[k,1:]>=mag[0,0])))
 save('injections',tests)
if __name__=='__main__':run()
