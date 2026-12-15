import numpy as np, json,csv,astropy
from pathlib import Path
from astropy import units as u
from astropy.coordinates import EarthLocation,SkyCoord,get_body_barycentric_posvel
from astropy.time import Time
from astropy.utils import iers
iers.conf.auto_download=False
c=299792458.
root=Path('../mlc8')
headers={row['id']:row['header'] for row in json.loads((root/'headers.json').read_bytes())}
peaks=list(csv.DictReader((root/'peaks.csv').open()))
a=[headers[int(row['id'])] for row in peaks]
assert all(h['source_name']=='HIP62207' for h in a) and len(a)==3
obs=np.array([float(row['hz']) for row in peaks])
f=obs[0]
dates=Time([h['tstart']+8*h['tsamp']/86400 for h in a],format='mjd',scale='utc')
t=(dates-dates[0]).sec
np.testing.assert_allclose(t,[0,750,1518],atol=.01)
ra=a[0]['src_raj']*15
dec=a[0]['src_dej']
assert all(abs(h['src_raj']*15-ra)<0.01 and abs(h['src_dej']-dec)<.01 for h in a)
def site(z):
 return EarthLocation.from_geodetic(-79-50/60-23.4/3600,38+25/60+59.2/3600,z*u.m)
def doppler(q,d,loc):
 v=q.radial_velocity_correction(obstime=d,location=loc).to_value(u.m/u.s)
 return f*(v-v[0])/(c+v[0])
q=SkyCoord(ra,dec,unit='deg')
pred=doppler(q,dates,site(806))
print('astropy',astropy.__version__,'numpy',np.__version__)
print('ra dec',ra,dec,'time',t,'observed changes',obs-f,'expected',pred)
orbit=get_body_barycentric_posvel('earth',dates)[1].xyz.to_value(u.m/u.s).T
rot=site(806).get_gcrs_posvel(dates)[1].xyz.to_value(u.m/u.s).T
V=orbit+rot
delta=(V-V[0])*f/c
n=q.cartesian.xyz.value
print('projected',delta@n,'rotation only',(rot-rot[0])@n*f/c,'orbit only',(orbit-orbit[0])@n*f/c)
np.testing.assert_allclose(delta@n,pred,atol=.05)
bound=np.linalg.norm(delta,axis=1)
print('all sky max',bound,'gap',obs-f-bound)
g=np.linspace(-1,1,11)
x,y=np.meshgrid(g,g)
qs=SkyCoord(ra+x.ravel(),dec+y.ravel(),unit='deg')
vs=np.array([doppler(qs[None,:],dates[:,None]+k*u.s,site(alt)) for k in [-18,0,18] for alt in [0,806,1100]])
print('stress min max',vs.min((0,2)),vs.max((0,2)))
width=abs(a[0]['foff']*1e6)
def ok(z):return np.max(abs(z-z[...,:1]-pred),axis=-1)<=2*width
rng=np.random.default_rng(170211)
m=4096
test=pred+rng.uniform(-.5,.5,(m,3))*width
order=np.argsort(rng.normal(size=(m,3)),axis=1)
swapped=np.take_along_axis(test,order,axis=1)
idn=(order==np.arange(3)).all(1)
chirp=test+rng.choice([-1,1],(m,1))*rng.uniform(.01,.35,(m,1))*t
print('injected stationary, reversed, shuffled, identical permutations, extra slope passes',ok(test).sum(),ok(-test).sum(),ok(swapped).sum(),idn.sum(),ok(chirp).sum())
assert ok(test).all() and not ok(-test).any() and not ok(chirp).any() and np.array_equal(ok(swapped),idn)
print('constant residual acceleration toward observer in m/s^2',(obs[-1]-f-pred[-1])*c/f/t[-1])
print('matches',ok(obs))
# Simple circular Earth spin at mean sidereal rate, geocentric velocities projected along the ray.
# Along eastward tangent, dot(n) is -cos(dec) * sin(hour angle).
theta=dates.sidereal_time('mean',longitude=site(806).lon).rad-np.deg2rad(ra)
approx=-7.292115e-5*6378137*np.cos(site(806).lat.rad)*np.cos(np.deg2rad(dec))*np.sin(theta)
coarse=(approx-approx[0])*f/c+(orbit-orbit[0])@n*f/c
print('spherical spin plus orbit',coarse)
assert abs(coarse-pred).max()<2
assert pred[2]<pred[1]<0 and obs[2]>obs[1]>obs[0] and not ok(obs)
