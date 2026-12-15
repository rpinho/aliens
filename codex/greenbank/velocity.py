"""First-order geometric observatory velocities. Offline builtin Astropy ephemeris."""
from astropy.coordinates import EarthLocation,get_body_barycentric_posvel
from astropy.time import Time
from astropy.utils import iers
import astropy.units as u
from diagnostics import *
iers.conf.auto_download=False
site=EarthLocation.from_geodetic(-79.839835,38.433121,807.43)
rows=[]
for i in range(0,12,2):
 h=d[i]
 times=Time(h['mjd']+(np.array(h['rows'])+.5)*h['dt']/86400,format='mjd',scale='utc')
 vel=get_body_barycentric_posvel('earth',times,ephemeris='builtin')[1].xyz.to_value(u.m/u.s)+site.get_gcrs_posvel(times)[1].xyz.to_value(u.m/u.s)
 for k,r in enumerate(h['rows']):rows.append(dict(scan=i,row=r,vx=vel[0,k],vy=vel[1,k],vz=vel[2,k]))
dump('velocities',rows)
