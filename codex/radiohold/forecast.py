import json,sys,hashlib,numpy as np
from pathlib import Path
from astropy.time import Time
from astropy.coordinates import EarthLocation,get_body_barycentric_posvel
from astropy.utils import iers
from astropy import units as u
from scipy.optimize import minimize
iers.conf.auto_download=False
p=Path('../mlc8')
if not p.exists():p=Path('../../../outputs/alien-life/mlc8')
sys.path.insert(0,str(p.resolve()))
import method as m
js=json.loads((p/'headers.json').read_text())
t=Time([a['header']['tstart']+m.dt*8/86400 for a in js],format='mjd',scale='utc')
mask=np.r_[0:7,8,10]
test=[np.r_[7,9,11],np.arange(12,18)]
site=EarthLocation.from_geodetic(-79-50/60-23.4/3600,38+25/60+59.2/3600,806*u.m)
top=EarthLocation.from_geodetic(site.lon,site.lat,1806*u.m)
def velocity(t):
 return (site.get_gcrs_posvel(t)[1].xyz+get_body_barycentric_posvel('earth',t)[1].xyz).to_value(u.m/u.s).T/299792458.
Z=(top.get_gcrs_posvel(t)[0].xyz-site.get_gcrs_posvel(t)[0].xyz).to_value(u.m).T/1000
v=velocity(t);vr=velocity((t[:,None]+m.x[None,:]*u.s).reshape(-1))
bins=np.array([101,85,68,51,35,19,-7,-46,-84])
grid=1926269531.25+70992297*m.df
f=bins*m.df;C=2*1725585937.5-(grid+f[6])
def projected(mat,rays):return f[6]-C*((mat-v[6])@rays.T)/(1+v[6]@rays.T)
def directions():
 n=2**22;candidate=[]
 for i in range(0,n,2**16):
  k=np.arange(i,i+2**16);z=1-2*(k+.5)/n;phi=np.pi*(3-5**.5)*k
  r=(1-z*z)**.5;d=np.c_[r*np.cos(phi),r*np.sin(phi),z]
  use=(abs(projected(v[mask],d)-f[:,None]).max(0)<=2*abs(m.df))&((Z[mask]@d.T).min(0)>=0)
  candidate.extend(d[use])
 d=np.array(candidate)
 best=[]
 def slack(q):
  x=q[:3];e=projected(v[mask],x)-f
  return np.r_[q[3]-e,q[3]+e,Z[mask]@x]
 for a in d[::max(1,len(d)//12)]:
  fit=minimize(lambda q:q[3],np.r_[a,6.],method='SLSQP',constraints=({'type':'ineq','fun':slack},{'type':'eq','fun':lambda q:q[:3]@q[:3]-1}),options={'ftol':1e-10,'maxiter':500})
  if fit.success and min(slack(fit.x))>=-1e-6:best.append(fit.x)
 n=min(best,key=lambda x:x[3]);x=n[:3]
 print('local solutions',len(best),'minimax',n.round(8),'horizon',np.degrees(np.arcsin(Z@x)).min().round(3))
 assert abs(n[3]-3.14718)<1e-4 and np.min(Z@x)>=0
 valid=d[(Z@d.T).min(0)>=0]
 print('spiral',len(d),'visible all',len(valid),'min altitude degrees',np.degrees(np.arcsin((Z@valid.T).min())).round(3))
 return x,valid
def schedules():
 x,d=directions();tt=(t-t[6]).sec
 coef=np.polyfit(tt[mask],f,1);l=np.polyval(coef,tt[:,None]+m.x[None,:])
 print('linear',coef,'max training residual',abs(np.polyval(coef,tt[mask])-f).max().round(4))
 a=projected(vr,np.vstack([x,d])).T.reshape(-1,18,16)
 print('max spread Hz by scan',np.ptp(a[1:].mean(-1),axis=0).round(2))
 print('linear minus image Hz',np.mean(l-a[0],axis=1).round(2))
 return np.concatenate([l[None,:,:],a])
if __name__=='__main__':
 a=schedules()
 np.save('tracks.npy',a)
 print(a.shape)
