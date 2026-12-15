from pathlib import Path
import requests,datetime as dt,json,numpy as np,csv,concurrent.futures,hashlib
base='https://archive-api.lco.global/frames/'
def query(pair):
 a,b=pair
 cache=Path('../cache')/(a.isoformat()+'-'+b.isoformat()+'.json')
 if cache.exists():return json.loads(cache.read_text())
 for i in range(3):
  try:
   r=requests.get(base,params=dict(start=a.isoformat(),end=b.isoformat(),covers='POINT(301.564386 44.456886)',limit=50,reduction_level=91,observation_type='EXPOSE'),timeout=40);r.raise_for_status()
   d=r.json()['results']
   if len(d)>=50:
    mid=a+(b-a)/2
    assert mid!=b and mid!=a
    return query((a,mid))+query((mid,b))
   cache.write_text(json.dumps(d));print(a,len(d),flush=True)
   return d
  except Exception as e:print(a,type(e).__name__,flush=True)
 raise RuntimeError(str(a))
def pull(r):
 p=Path('../data')/f"{r['id']}.fits.fz"
 for k in range(3):
  try:
   if not p.exists():
    row=r if 'url'in r and k==0 else requests.get(base+str(r['id'])+'/',timeout=30).json()
    d=requests.get(row['url'],timeout=70)
    d.raise_for_status();assert d.content.startswith(b'SIMPLE');p.write_bytes(d.content)
   q=p.read_bytes();print(r['id'],len(q),flush=True);return dict(id=r['id'],sha=hashlib.sha256(q).hexdigest(),size=len(q))
  except Exception as e:print(r['id'],type(e).__name__,flush=True)
 return dict(id=r['id'],error='unavailable')
def batch(a,b):
 dates=[a+dt.timedelta(days=i)for i in range(0,(b-a).days,4)]+[b]
 with concurrent.futures.ThreadPoolExecutor(4)as pool:arr=list(pool.map(query,zip(dates,dates[1:])))
 rows=list({r['id']:r for r in sum(arr,[]) if r['INSTRUME']in ['sq39','kb24']and r['FILTER'] in ['B','ip']}.values())
 return sorted(rows,key=lambda r:r['DATE_OBS'])
def strip(rows):
 return [{k:r[k]for k in ['id','DATE_OBS','filename','INSTRUME','SITEID','FILTER','EXPTIME','PROPID','OBJECT']}for r in rows]
if __name__=='__main__':
 Path('../cache').mkdir(exist_ok=True)
 rows=batch(dt.datetime(2023,4,17),dt.datetime(2023,7,18))
 Path('../all.json').write_text(json.dumps(rows))
 Path('all.json').write_text(json.dumps(strip(rows),indent=1))
