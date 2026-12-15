from common import *
def load():
 rows=sorted(json.load(open('april.json'))+json.load(open('may.json')),key=lambda r:r['DATE_OBS'])
 assert len(set(r['id']for r in rows))==len(rows)
 for r in rows:
  r['date']=r['DATE_OBS'].rstrip('Z')
  r['exposure']=r['EXPTIME'];r['camera']=r['INSTRUME']
 t=Time([r['date']for r in rows],scale='utc',location=EarthLocation.from_geocentric(0,0,0,unit=u.m))+np.array([r['exposure']for r in rows])*u.s/2
 bjd=(t.tdb+t.light_travel_time(loc)).jd
 for r,t in zip(rows,bjd):r['mid']=t
 return rows
def groups(rows):
 visits=[]
 for c in sorted(set(r['camera']for r in rows)):
  v=[]
  for r in [q for q in rows if q['camera']==c]:
   if v and (r['mid']-v[-1]['mid']>.01):
    visits.append(v);v=[]
   v.append(r)
  if v:visits.append(v)
 return sorted(visits,key=lambda v:v[0]['mid'])
def tabulate():
 rows=load();out=[]
 for k,v in enumerate(groups(rows)):
  x=np.array([r['mid']for r in v])
  vals=model(x[:,None]-t0-2*np.array([1035.10,1035.11,1035.12]))
  q=dict(i=k,site=v[0]['SITEID'],camera=v[0]['camera'],start=v[0]['date'],n=len(v),tmin=x.min()-2457000,tmax=x.max()-2457000,mins=np.ptp(x)*1440,span=np.ptp(vals,axis=0).max(),minspan=np.ptp(vals,axis=0).min())
  out.append(q);print(k,q['site'],q['camera'],q['n'],*(round(q[h],4)for h in ['tmin','tmax','mins','span','minspan']))
 write('groups.csv',out)
if __name__=='__main__':tabulate()
