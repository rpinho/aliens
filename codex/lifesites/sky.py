import numpy as np, astropy.units as u
from astropy.coordinates import SkyCoord, EarthLocation, AltAz, get_sun,TETE
from astropy.time import Time
from astropy.utils import iers
import csv
iers.conf.auto_download=False
target=SkyCoord(301.564386,44.456886,unit='deg')
def alt(lat,H,d):
 a,b,c=(np.deg2rad(lat),np.deg2rad(H),np.deg2rad(d))
 return np.rad2deg(np.arcsin(np.clip(np.sin(a)*np.sin(c)+np.cos(a)*np.cos(c)*np.cos(b),-1,1)))
def verify():
 rng=np.random.default_rng(1876)
 n=4096
 t=Time(rng.uniform(2461420,2461468,n),format='jd',scale='utc')
 lat=rng.uniform(-85,85,n);lon=rng.uniform(-180,180,n)
 sky=SkyCoord(rng.uniform(0,360,n),np.rad2deg(np.arcsin(rng.uniform(-1,1,n))),unit='deg')
 loc=EarthLocation.from_geodetic(lon*u.deg,lat*u.deg)
 for star in [sky,get_sun(t)]:
  eq=star.transform_to(TETE(obstime=t));h=t.sidereal_time('apparent','greenwich').deg+lon-eq.ra.deg
  a=alt(lat,h,eq.dec.deg);z=star.transform_to(AltAz(obstime=t,location=loc)).alt.deg
  print('direct vs astropy maximum degrees',round(abs(a-z).max(),5));assert abs(a-z).max()<.005
  assert np.mean(abs(a-alt(lat,h[rng.permutation(n)],eq.dec.deg))>1)>.90
 # independent geometric limit. At night the altitude advantage of the star is at most its angular distance from the Sun
 sun=get_sun(t);q=sky.transform_to(TETE(obstime=t));g=sun.transform_to(TETE(obstime=t))
 assert np.all(alt(lat,h+g.ra.deg-q.ra.deg,q.dec.deg)-alt(lat,h,g.dec.deg)<=q.separation(g).deg+1e-5)
 center=rng.integers(-1440,1440,n);off=rng.uniform(-630,630,n)
 assert np.all(abs((center+off)-center)<=630)
def survey(mid,shift):
 start=Time(mid,scale='utc')
 minutes=np.arange(-630-shift,631+shift)
 t=start+minutes*u.min
 frame=TETE(obstime=t);eq=target.transform_to(frame);g=get_sun(t).transform_to(frame)
 h=t.sidereal_time('apparent','greenwich').deg
 L=np.arange(-180,180,1);lat=np.arange(0,91,1)
 print('mid',mid,'span',len(t),'elongation',np.round(np.percentile(eq.separation(g).deg,[0,100]),2))
 idx=np.arange(0,len(t),10)
 if idx[-1]!=len(t)-1:idx=np.r_[idx,len(t)-1]
 records=[]
 thresholds=[(25,-12),(30,-18),(20,-6)]
 maxima=np.full((len(thresholds),len(idx)),-100.)
 def calc(i):
  return alt(i,h[idx]+L[:,None]-eq.ra.deg[idx],eq.dec.deg[idx]),alt(i,h[idx]+L[:,None]-g.ra.deg[idx],g.dec.deg[idx])
 for j,i in enumerate(lat):
  a,b=calc(i)
  for k,(cut,twilight)in enumerate(thresholds):
   maxima[k]=np.maximum(maxima[k],np.where(b<twilight,a,-100).max(0))
   yes=(a>=cut)&(b<twilight);N=np.sum(yes,axis=1)
   if i%5==0:records.append([cut,twilight,i,L[np.argmax(N)],N.max(),np.sum(N>0),int(yes.any(axis=0).sum())])
 print('max available altitude ranges',np.round(maxima.min(axis=1),1),np.round(maxima.max(axis=1),1))
 for k,(cut,twilight)in enumerate(thresholds):
  print(cut,twilight,'all longitudes, lat step 5, min,max lat with any, max samples of',len(idx))
  yes=[r for r in records if r[0]==cut and r[4]>0]
  if yes:print(yes[0][2],yes[-1][2],max(yes,key=lambda r:r[4]))
  else:print('none')
 with open('grid'+str(shift)+'.csv','w')as f:
  w=csv.writer(f);w.writerow('alt twilight lat best_lon most_n longitudes total_times'.split());w.writerows(records)
if __name__=='__main__':
 verify()
 for r,margin in zip(list(csv.DictReader(open('input.csv')))[3:],[29,1446]):
  survey(r['middle'],margin)
