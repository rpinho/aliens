import numpy as np
from astropy.coordinates import EarthLocation,SkyCoord
from astropy import units as u
from astropy.time import Time
from astropy.utils import iers
iers.conf.auto_download=False
df=-2.835503418452676
dt=17.986224128
F=1926269531.25+150881280*df
x=(np.arange(16)-7.5)*dt
tr=np.array([0.,795.,1584.])
hs=1498445150.-F+np.array([-738.3659007549286,-746.8724110126495,-814.9244930744171])
dr=np.array([.04,-.07,-.09])
target=SkyCoord(20.207221111111114*15,-12.05945,unit='deg')
site=EarthLocation.from_geodetic(-79-50/60-23.4/3600,38+25/60+59.2/3600,806*u.m)
period=np.geomspace(1800,172800,4096)
sc=np.repeat([abs(df),.01],3)
def bary(t):
 t=np.asarray(t);a=np.r_[0,t.ravel()];dates=Time(57514+(40640+dt*8+a)/86400,format='mjd',scale='utc')
 v=target.radial_velocity_correction(obstime=dates,location=site).to_value(u.m/u.s)
 return (F*(v[1:]-v[0])/(299792458.+v[0])).reshape(t.shape)
def basis(t,omega,der=False):
 a=omega[:,None]*t
 if der:return np.stack([np.zeros_like(a),-omega[:,None]*np.sin(a),omega[:,None]*np.cos(a)],2)
 return np.stack([np.ones_like(a),np.cos(a),np.sin(a)],2)
def design(quad=False):
 if quad:
  return np.vstack([np.stack([np.ones(3),tr,tr**2/2],1),np.stack([np.zeros(3),np.ones(3),tr],1)])[None]
 om=2*np.pi/period
 return np.concatenate([basis(tr,om),basis(tr,om,True)],axis=1)
def estimate(a,y):
 p=np.linalg.pinv(a/sc[None,:,None])@(y/sc)
 e=np.einsum('qij,qj->qi',a,p)-y
 loss=((e/sc)**2).sum(1);ok=(abs(e/sc)<=2).all(1)
 return p,e,np.argmin(loss),ok
def train(report=False):
 out={}
 for name,off in [('local',np.zeros(6)),('stellar',np.r_[bary(tr),(bary(tr+1)-bary(tr-1))/2])]:
  y=np.r_[hs,dr]-off
  if report:print(name,'constant carrier with free offset, max Hz, derivative Hz/s',round(np.ptp(y[:3])/2,4),round(max(abs(y[3:])),6))
  for quad in [False,True]:
   a=design(quad);p,e,b,ok=estimate(a,y)
   label=name+('_quad'if quad else '_circle')
   om=0 if quad else 2*np.pi/period[b]
   out[label]=[p[b],om]
   if report:
    accel=abs(p[b,2]) if quad else om**2*np.linalg.norm(p[b,1:])
    print(label,'P',round(float(period[b] if not quad else 0),3),'peak jerk m/s^3',round(accel*299792458./F,6),'errors',e[b].round(5))
    if not quad:print('peak acceleration m/s^2',round(om*np.linalg.norm(p[b,1:])*299792458./F,6))
    if not quad:print('passing',ok.sum(),'period span',period[ok][[0,-1]].round(3)if ok.any()else [])
 return out
def predict(model,t):
 out={}
 shape=t.shape
 v=bary(t)
 for name,(p,omega)in model.items():
  f=p[0]+t*(p[1]+p[2]*t/2) if not omega else (basis(t.ravel(),np.array([omega]))[0]@p).reshape(shape)
  out[name]=f+(v if name.startswith('stellar')else 0)
 return out
if __name__=='__main__':
 import json,re
 from pathlib import Path
 a=json.loads(Path('catalog.json').read_text())['data']
 times=np.array([int(re.search('guppi_57514_([0-9]+)',next(r['url']for r in a if r['id']==i))[1])-40640 for i in [*range(70363,70379,3),*range(70399,70415,3)]])
 out=train(True)
 for name,f in predict(out,times[:,None]+x).items():print(name,'first and last integration offsets Hz',f[:,[0,-1]].round(4))
