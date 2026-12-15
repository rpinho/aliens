"""Compute line-of-sight observatory acceleration from GBT at real vs literal times."""
from astropy.coordinates import EarthLocation,get_body_barycentric_posvel,SkyCoord
from astropy.time import Time
from astropy.utils import iers
import astropy.units as u
import json,csv,numpy as np
from pathlib import Path
iers.conf.auto_download=False
site=EarthLocation.from_geodetic(-79.839835,38.433121,807.43)
ref=dict(GJ412B=1151.94082,HIP100064=1412.48393,HIP54677=1412.48393,HIP21556=1359.9441,HIP99572=1498.44515,HIP116215=1814.54601)
def run():
 rows=[]
 for c in json.loads(Path('clocks.json').read_text()):
  a=c['snapshot'];h=a['header'];t=c['target'];span=h['tsamp']*a['shape'][0]
  times=Time(np.array([h['tstart'],h['tstart']+span/86400,float(c['stamp']),float(c['stamp'])+span/86400]),format='mjd',scale='utc')
  s=SkyCoord(a['ra']*u.deg,a['decl']*u.deg)
  vel=get_body_barycentric_posvel('earth',times,ephemeris='builtin')[1].xyz.to_value(u.m/u.s)+site.get_gcrs_posvel(times)[1].xyz.to_value(u.m/u.s)
  v=s.cartesian.xyz.value@vel
  corr=s.radial_velocity_correction(obstime=times,location=site).to_value(u.m/u.s)
  f=ref[t]*1e6/299792458./span
  slopes=np.diff(v)[::2]*f
  rival=np.diff(corr)[::2]*f
  assert np.allclose(rival,slopes,atol=.0001)
  rows.append([t,c['drift'],*np.round(slopes,6),round(float(rival[0]),6)])
 print(rows)
 with open('sky.csv','w') as o:
  w=csv.writer(o,lineterminator='\n');w.writerow(['target','figure_Hz_s','geometry_Hz_s','literal_geometry_Hz_s','BERV_Hz_s']);w.writerows(rows)
if __name__=='__main__':run()
