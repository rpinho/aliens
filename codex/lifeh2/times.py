from input import *
def data():
 a=list(csv.DictReader(r for r in open(folder/'patrol.csv')if not r.startswith('#')))
 t=np.array([float(r['bjd'])for r in a])
 good=np.array([q['quality']=='0'and q['detected']=='1'and q['band']=='g'and float(q['mag_err'])>0 for q in a])
 h=read('history.csv')
 times=np.array([float(q['mjd'])for q in h])
 sky=SkyCoord(43.54838*u.deg,5.88244*u.deg)
 tm=Time(times,scale='utc',format='mjd',location=EarthLocation.from_geocentric(0,0,0,unit='m'))
 b=(tm.tdb+tm.light_travel_time(sky)).jd
 return a,t,good,times,b
def main():
 a,t,good,m,b=data();rows=[];out=[]
 print(len(a),sum(good),good[t>2461000].sum())
 for time,x in zip(m,b):
  d=(t-x)*24;ok=np.where(good)[0]
  j=ok[np.argmin(abs(d[ok]))]
  rows.append(dict(mjd=time,dt=d[j],camera=a[j]['camera'],field=a[j]['field'],n05=sum(good&(abs(d)<.5)),n25=sum(good&(abs(d)<2.5)),n12=sum(good&(abs(d)<12))))
  if time in [61069.66197,61070.7492]:
   for k in np.argsort(d):
    if abs(d[k])<24:
     out.append(dict(mjd=time,dt=d[k],camera=a[k]['camera'],field=a[k]['field'],q=a[k]['quality'],detected=a[k]['detected']))
 write('timing.csv',rows)
 if out:write('critical.csv',out)
if __name__=='__main__':main()
