from match import *
from solve import *
from astropy.coordinates import SkyCoord
import astropy.units as u
def candidates(n):
 a=np.array([[float(r[k])for k in ['jd_time','bjd','ra','dec','theta','pf']]for r in rows('field'+str(n))])
 a=a[np.argsort(a[:,0])]
 r=stars('dr4')[main];sky=SkyCoord(float(r['ra'])*u.deg,float(r['dec'])*u.deg)
 line=SkyCoord(a[:,2]*u.deg,a[:,3]*u.deg)
 off=sky.separation(line).deg
 err=[];out=[]
 for seq in np.split(np.arange(len(a)),np.where(np.diff(a[:,0])>.001)[0]+1):
  j=seq[off[seq].argmin()]
  if off[j]>.55:continue
  assert j>0 and j<len(a)-1 and a[j+1,0]-a[j-1,0]<.001
  slope=line[j-1].position_angle(line[j+1]).rad
  err.append(np.rad2deg(np.arcsin(np.sin(slope-np.deg2rad(a[j,4])))))
  pred=sky.separation(line[j]).deg*abs(np.sin(sky.position_angle(line[j]).rad-slope))
  x=off[j-1:j+2]**2
  curvature=x[0]+x[2]-2*x[1]
  b=.5*(x[0]-x[2])/curvature
  sep=np.sqrt(max(0,x[1]-.5*curvature*b*b))
  assert abs(sep-pred)<.002
  out.append([n,sep,a[j,1]+b*10/86400+2455197.5,a[j,4],a[j,5]])
 print(n,'angular error deg',np.round(np.quantile(abs(np.array(err)),[.5,.99,1]),4))
 return out
def sim(a,seed=910):
 t=a[:,2]-2458730.164;th=np.deg2rad(a[:,3]);s,c=np.sin(th),np.cos(th)
 X=design(t,s,c,a[:,4])
 # calibrate a hypothetical visit weight to the catalogue parallax uncertainty
 pp=float(stars('dr4')[main]['parallax_error']);sig=pp/np.sqrt(np.linalg.inv(X.T@X)[4,4])
 print('modeled visits',len(a),'individual uas',round(1000*sig,2))
 for fac in (1.,2.):
  calibrate(t,s,c,X,np.full(len(t),sig*fac),np.zeros(len(t)),seed)
if __name__=='__main__':
 a=np.array(candidates(1)+candidates(2));a=a[a[:,2].argsort()]
 for cap in [.30,.35,.40]:print('nominal half-width',cap,'possible center passes',sum(a[:,1]<cap))
 a=a[a[:,1]<.35]
 np.savetxt('cadence.csv',a,delimiter=',',header='fov,deg,approx_bjd_tcb,scan_deg,al_factor')
 sim(a)
