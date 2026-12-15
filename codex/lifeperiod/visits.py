from epoch import *
from gaps import *
import requests,concurrent.futures
def primary():
 return [(f'G{i+1:02d}',l,r)for i,(l,r) in enumerate(intervals(physical))]+[(f'W{i+1}',l,r)for i,(l,r) in enumerate(P) if i>=3]
def query(bounds):
 from datetime import datetime
 l,r=bounds
 start=Time(l,format='jd',scale='utc').isot
 end=Time(r,format='jd',scale='utc').isot
 out=[]
 url='https://archive-api.lco.global/frames/'
 for attempt in range(3):
  try:
   par=dict(start=start,end=end,covers='POINT(301.564386 44.456886)',limit=50,reduction_level=91,observation_type='EXPOSE')
   resp=requests.get(url,params=par,timeout=40)
   resp.raise_for_status();z=resp.json()['results']
   if len(z)==50:
    assert r-l>.02
    return query((l,(l+r)/2))+query(((l+r)/2,r))
   for row in z:out.append({k:row[k]for k in ['id','SITEID','INSTRUME','FILTER','DATE_OBS','EXPTIME','PROPID']})
   print(start,end,len(out),flush=True)
   return [dict(start=l,end=r,rows=out)]
  except Exception as e:print(type(e).__name__,flush=True)
 return [dict(start=l,end=r,error='unavailable')]
if __name__=='__main__':
 bounds=[]
 for lab,l,r in primary():
  for n in [-2,-1,1,2]:
   x,y=sorted([T0+l*n,T0+r*n])
   if x>Time('2026-12-11').jd or y<Time('2014-01-01').jd:continue
   bounds.append((x-.55,y+.55))
 with concurrent.futures.ThreadPoolExecutor(3)as pool:res=list(pool.map(query,bounds))
 Path('archive.json').write_text(json.dumps(sum(res,[]),indent=1))
