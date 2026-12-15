from pathlib import Path
import numpy as np, json, csv
from astropy.time import Time
import astropy.units as u
from astropy.coordinates import EarthLocation,get_body_barycentric_posvel,SkyCoord
from astropy.utils import iers
iers.conf.auto_download=False
D=Path('../mlc8')
if not D.exists():D=Path('../../../outputs/alien-life/mlc8')
t=Time([h['header']['tstart']+8*h['header']['tsamp']/86400 for h in json.loads((D/'headers.json').read_bytes()) if h['header']['source_name']=='HIP62207'],format='mjd',scale='utc')
f=np.array([float(r['hz']) for r in csv.DictReader((D/'peaks.csv').open())])
site=EarthLocation.from_geodetic(-79-50/60-23.4/3600,38+25/60+59.2/3600,806*u.m)
pos,rot=site.get_gcrs_posvel(t)
vel=(rot.xyz+get_body_barycentric_posvel('earth',t)[1].xyz).to_value(u.m/u.s).T
G=2*1725585937.5-f[0];c=299792458.
s=-(f[-1]-f[0])
U=G*(vel[-1]-vel[0])/c-s*vel[0]/c
n=U/np.linalg.norm(U);a=s/np.linalg.norm(U)
z=pos.xyz.value.T
z/=np.linalg.norm(z,axis=1,keepdims=True)
v=z[0]-n*(z[0]@n)
ray=a*n+np.sqrt(1-a*a)*v/np.linalg.norm(v)
q=SkyCoord(np.arctan2(ray[1],ray[0]),np.arcsin(ray[2]),unit='rad')
assert np.allclose(q.cartesian.xyz.value,ray)
corr=q.radial_velocity_correction(location=site,obstime=t).to_value(u.m/u.s)
delta=-G*(corr-corr[0])/(c+corr[0])
print('hypothetical image',G,'predicted apparent rise',delta.round(4),'geocentric altitude',np.rad2deg(np.arcsin(z@ray)).round(2))
print('max absolute error',np.max(abs(delta-(f-f[0]))))
print('gap Hz, bins, carrier ppb',(f[-1]-f[0]-186.11)*np.array([1,1/2.835503418452676,1e9/f[0]]))
assert (z@ray>0).all() and abs(delta[-1]+s)<.05
