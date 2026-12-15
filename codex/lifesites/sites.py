from sky import *
from astropy.coordinates import get_body
locations=[('Teide',28.3,-16.51),('McDonald',30.68,-104.02),('Svalbard',78.148,16.043),('Eureka',80.,-86.)]
def calc(r,margin):
 rng=np.random.default_rng(911)
 minutes=np.arange(-630-margin,631+margin)
 t=Time(r['middle'],scale='utc')+minutes*u.min
 fr=TETE(obstime=t)
 eq=target.transform_to(fr);sun=get_sun(t).transform_to(fr)
 moon=get_body('moon',t).transform_to(fr);print('min Moon separation',round(float(eq.separation(moon).deg.min()),2))
 h=t.sidereal_time('apparent','greenwich').deg
 print(r['window'],t[0].isot,t[-1].isot)
 def evaluate(a,b):
  yes=(a>=25)&(b < -12)
  m=rng.integers(-margin,margin+1,8192)+margin
  starts=m;ends=m+1260
  both=yes[starts]&yes[ends]
  counts=np.r_[0,yes.cumsum()]
  full=(counts[ends+1]-counts[starts])==1261
  for k in range(0,len(m),8):assert np.all(yes[starts[k]:ends[k]+1])==full[k]
  assert np.all(both[full])
  return [int(yes.sum()),int(both.sum()),int(full.sum()),int(sum((a>=30)&(b< -18))),int(sum((a>=20)&(b< -6)))]
 if r['window']=='4':
  assert evaluate(minutes*0+40,minutes*0-20)[:3]==[len(t),8192,8192]
  assert evaluate(minutes*0+20,minutes*0-20)[:3]==[0,0,0]
 paired=np.zeros(len(t),bool);pair2=paired.copy()
 for name,lat,lon in locations:
  a=alt(lat,h+lon-eq.ra.deg,eq.dec.deg);b=alt(lat,h+lon-sun.ra.deg,sun.dec.deg)
  i=np.arange(0,len(t),7)
  fr2=AltAz(location=EarthLocation.from_geodetic(lon*u.deg,lat*u.deg),obstime=t[i])
  assert np.max(abs(a[i]-target.transform_to(fr2).alt.deg))<.005
  assert np.max(abs(b[i]-get_sun(t[i]).transform_to(fr2).alt.deg))<.005
  print(name,evaluate(a,b),'range star, max Sun',np.round([min(a),max(a),max(b)],2),'dark star max',round(float(max(a[b< -12])),2) if (b< -12).any() else None)
  if lat>75:
   paired|=(a>=25)&(b< -12);pair2|=(a>=30)&(b< -18)
  yes=np.flatnonzero((a>=25)&(b< -12))
  for z in np.split(yes,np.where(np.diff(yes)>1)[0]+1):
   if len(z):print(' ',t[z[0]].isot,t[z[-1]].isot)
 print('Arctic union primary/strict',int(paired.sum()),int(pair2.sum()),'of',len(t))
 if r['window']=='4':
  assert paired.all()
  assert all(paired[center:center+1261].all()for center in range(2*margin+1))
for r,margin in zip(list(csv.DictReader(open('input.csv')))[3:],[29,1446]):calc(r,margin)
