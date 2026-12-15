import numpy as np,json,hashlib
from pathlib import Path
from astropy.coordinates import EarthLocation,get_body_barycentric_posvel
from astropy.time import Time
from astropy.utils import iers
from astropy import units as u
iers.conf.auto_download=False
p=Path('../mlc8')
js=json.loads((p/'headers.json').read_text())
pix=np.load(p/'window.npz')['y']
freq=[];dates=[]
for i,k in zip([0,1,2,3,4,5,6,8,10],[101,85,68,51,35,19,-7,-46,-84]):
 h=js[i]['header'];df=h['foff']*1e6
 z=pix[i];assert hashlib.sha256(z.tobytes()).hexdigest()==js[i]['sha']
 z=z.astype(float);z-=np.median(z,1)[:,None];z/=np.median(abs(z),1)[:,None]
 peak=[]
 for r in np.arange(-30,31)/100:
  trail=np.rint((np.arange(16)-7.5)*h['tsamp']*r/df).astype(int)
  score=sum(z[j,8192-512+q:8192+512+q] for j,q in enumerate(trail))
  peak.append((score.max(),int(score.argmax())-512))
 assert max(peak)[1]==k
 freq.append(h['fch1']*1e6+(round((1724970630-h['fch1']*1e6)/df)+k)*df)
 dates.append(h['tstart']+8*h['tsamp']/86400)
t=Time(dates,format='mjd',scale='utc')
site=EarthLocation.from_geodetic(-79-50/60-23.4/3600,38+25/60+59.2/3600,806*u.m)
p0,v0=site.get_gcrs_posvel(t)
top=EarthLocation.from_geodetic(site.lon,site.lat,1806*u.m)
z=(top.get_gcrs_posvel(t)[0].xyz-p0.xyz).to_value(u.m).T/1000
v=(v0.xyz+get_body_barycentric_posvel('earth',t)[1].xyz).to_value(u.m/u.s).T/299792458.
freq=np.array(freq)
def norm(a):return np.linalg.norm(a,axis=-1)
def unit(a):return a/norm(a)[...,None]
def feasible(A,b):
 # Maximize z coordinate over the spherical polygon. Check all 0,1,2 active constraint cases.
 d=norm(A);A=A/d[:,None];b=b/d
 if np.any(b < -1-1e-11):return None
 g=np.array([0.,0.,1.])
 tang=np.cross(A,np.cross(A,g));idx=(norm(tang)>1e-10)&(abs(b)<=1)
 single=b[idx,None]*A[idx]+np.sqrt(np.maximum(0,1-b[idx]**2))[:,None]*unit(tang[idx])
 i,j=np.triu_indices(len(A),1)
 ax=np.cross(A[i],A[j]);den=norm(ax);l=den>1e-9
 ax=unit(ax[l]);i=i[l];j=j[l]
 base=(b[i,None]*np.cross(A[j],ax)+b[j,None]*np.cross(ax,A[i]))/den[l,None]
 l=norm(base)<=1
 plus=ax[l]*np.sqrt(np.maximum(0,1-norm(base[l])**2))[:,None]
 cand=np.vstack([-g,g,single,base[l]+plus,base[l]-plus])
 ok=(cand@A.T<=b+1e-9).all(1)
 if ok.any():return cand[ok][0]
def solve(F,sel,lim,orient):
 L=np.delete(np.arange(len(F)),6);L=L[L>=sel]
 D=F[L]-F[6]
 m=F[6]*(v[L]-v[6])
 def pred(n):return m@n/(1+v[6]@n)
 def attempt(tol):
  rhs=np.r_[tol+D,tol-D];a=np.r_[m,-m]-rhs[:,None]*v[6]
  if lim is not None:
   a=np.vstack([a,-z[sel:]]);rhs=np.r_[rhs,np.full(9-sel,-np.sin(np.deg2rad(lim)))]
  w=feasible(a@orient,rhs)
  if w is not None:
   n=orient@w
   assert np.max(abs(pred(n)-D))<=tol+.00001
   if lim!=None:assert min(z[sel:]@n)>=np.sin(np.deg2rad(lim))-1e-8
   return n
 lo=0;hi=1200
 for _ in range(32):
  mid=(hi+lo)/2
  if attempt(mid) is None:lo=mid
  else:hi=mid
 w=attempt(hi+1e-5)
 return hi,np.rad2deg(np.arcsin(z[sel:]@w)).min(),pred(w)-D
rng=np.random.default_rng(112)
V=unit(rng.normal(size=(4096,3)))
A=freq[6]*(v-v[6])
D=A@V.T/(1+v[6]@V.T)
recovered=np.linalg.lstsq(A,D,rcond=None)[0].T
assert norm(unit(recovered)-V).max()<1e-5
order=np.argsort(rng.random(D.T.shape),axis=1)
shuffle=np.take_along_axis(D.T,order,1).T
shuffle-=shuffle[6].copy()
false=norm(np.linalg.lstsq(A,shuffle,rcond=None)[0].T)
print('4096 projections recovered. shuffled inferred length within 1 percent',np.sum(abs(false-1)<.01))
for sign,F in [(1,freq),(-1,2*1725585937.5-freq)]:
 for sel in [6,0]:
  for lim in [None,-2,0,2]:
   a,h,r=solve(F,sel,lim,np.eye(3))
   for _ in range(3):
    b,_,_=solve(F,sel,lim,np.linalg.qr(rng.normal(size=(3,3)))[0])
    assert abs(a-b)<1e-5
   print(sign,9-sel,lim,round(a,5),round(a/abs(df),4),round(float(h),4),np.round(r,3))
