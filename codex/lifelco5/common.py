import numpy as np,csv,json,sys,warnings,hashlib
from scipy.spatial import cKDTree
from pathlib import Path
from astropy.io import fits
from astropy.coordinates import EarthLocation,SkyCoord
from astropy.time import Time
from astropy.utils import iers
import astropy.units as u
iers.conf.auto_download=False
warnings.filterwarnings('ignore',category=RuntimeWarning)
t0=2458730.164
T=t0+1367.8
CAM=['sq39','kb24'];BAND=['B','ip']
ids='2081900940499099136'
loc=SkyCoord(301.564291,44.45682,unit='deg')
def write(name,rows):
 with open(name,'w')as fd:
  o=csv.DictWriter(fd,list(rows[0]),lineterminator='\n');o.writeheader()
  for r in rows:o.writerow({k:(f'{v:.12f}'if isinstance(v,(np.floating,float))else v)for k,v in r.items()})
def stars():
 a=list(csv.DictReader(open('gaia.csv')));a.sort(key=lambda r:r['source_id']!=ids)
 def col(k):return np.array([float(r[k]or 'nan')for r in a])
 scale=np.array([np.cos(np.deg2rad(44.456886)),1.])*3600
 pm=np.nan_to_num(np.stack([col('pmra'),col('pmdec')],axis=1))
 xy=np.stack([col('ra'),col('dec')],axis=1)+pm*.00742/scale
 mag=col('phot_g_mean_mag');color=col('bp_rp')
 sep=cKDTree(xy[mag<16]*scale).query(xy*scale,k=2)[0][:,1]
 ok=(mag<15.5)&(sep>9)
 return np.array([r['source_id']for r in a])[ok],xy[ok],scale,mag[ok],color[ok]
sid,pos,scale,mag,bg=stars()
assert sid[0]==ids
def astro(meta):
 for c in CAM:
  rows=[r for r in meta if r['camera']==c]
  if not rows:continue
  z=rows[0]
  site=EarthLocation.from_geodetic(z['lon'],z['lat'],z['height'])
  q=Time([r['date']for r in rows],scale='utc',location=site)
  for sign,field in [(0,'start'),(.5,'mid'),(1,'end')]:
   t=q+np.array([r['exposure']for r in rows])*u.s*sign
   d=(t.tdb+t.light_travel_time(loc)).jd
   for r,m in zip(rows,d):r[field]=m
def model(x,hours=21):return np.clip((hours/48-abs(x))/.18,0,1)
