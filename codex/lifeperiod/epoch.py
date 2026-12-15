from common import *
import erfa,datetime
src=SkyCoord(301.564386,44.456886,unit='deg')
origin=EarthLocation.from_geocentric(0,0,0,unit=u.m)
def utc(value):
 t=Time(value,format='jd',scale='tdb',location=origin)
 q=t
 for i in range(3):
  q=t-q.light_travel_time(src,kind='barycentric')
 assert abs((q+q.light_travel_time(src)-t).to_value('s'))<.001
 return q.utc
def check(value):
 # Direct vector projection and Unix conversion, omitting <=2 ms periodic TDB−TT.
 ra,dec=np.deg2rad([301.564386,44.456886])
 s=np.array([np.cos(ra)*np.cos(dec),np.sin(ra)*np.cos(dec),np.sin(dec)])
 x=erfa.epv00(2451545.,value-2451545.)[1][0]
 sec=np.dot(x,s)*499.004783836
 # Historical leap seconds, sufficient for dates tested (2009–2027).
 leaps=34+sum(value>d for d in [2456109.5,2457204.5,2457754.5])
 return datetime.datetime.fromtimestamp((value-2440587.5)*86400-sec-32.184-leaps,datetime.timezone.utc)
def iso(v):
 q=utc(v)
 assert abs((q.to_datetime(timezone=datetime.timezone.utc)-check(v)).total_seconds())<.08
 return q.isot
if __name__=='__main__':
 rows=[]
 for i,((a,b),(c,d),(e,f))in enumerate(zip(P,B,U),start=1):
  l=T0+2*a;r=T0+2*b;m=T0+a+b
  rows.append(dict(window=i,minP=a,maxP=b,left=l,mid=m,right=r,earliest_center=iso(l),middle=iso(m),latest_center=iso(r),first_contact=iso(l-.4375),last_contact=iso(r+.4375),earliest_plus_epoch_error=iso(l-.4375-.004),latest_plus_epoch_error=iso(r+.4375+.004),center_minutes=2*(b-a)*1440,published_BJD_start=c,published_BJD_end=d,published_minutes=(d-c)*1440,published_UTC_start=e,published_UTC_end=f,published_UTC_minutes=(Time(f)-Time(e)).to_value('min'),barycentric_s=(m-utc(m).jd)*86400))
 write('epoch.csv',rows)
