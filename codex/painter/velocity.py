from astropy.coordinates import EarthLocation,get_body_barycentric_posvel
from astropy.time import Time
from astropy.utils import iers
import astropy.units as u
from measure import *
iers.conf.auto_download=False
gbt=EarthLocation.from_geodetic(-79.839835,38.433121,807.43)
rows=[]
for i in [38,40,42]:
 times=Time(h[i]['ts']+(np.arange(16)+.5)*h[i]['dt']/86400,format='mjd',scale='utc')
 vel=get_body_barycentric_posvel('earth',times,ephemeris='builtin')[1].xyz.to_value(u.m/u.s)+gbt.get_gcrs_posvel(times)[1].xyz.to_value(u.m/u.s)
 for k in range(16):rows.append(dict(scan=i,row=k,vx=vel[0,k],vy=vel[1,k],vz=vel[2,k]))
dump('velocities',rows)
