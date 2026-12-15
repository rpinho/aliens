from astropy.time import Time
from astropy.coordinates import SkyCoord,EarthLocation
from astropy.utils import iers
import astropy.units as u
import numpy as np,csv
iers.conf.auto_download=False
T=2458730.164
def read(p):return list(csv.DictReader(open(p)))
def bjd(v):
 t=Time(v,format='jd',scale='utc',location=EarthLocation.from_geocentric(0,0,0,unit='m'))
 return (t.tdb+t.light_travel_time(SkyCoord(301.564386*u.deg,44.456886*u.deg))).jd
