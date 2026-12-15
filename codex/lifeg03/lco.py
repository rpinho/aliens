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
def main():
 from collections import Counter
 start=dt.datetime(2016,7,19);dates=[start+dt.timedelta(days=i)for i in range(46)]
 for p in ['../cache','../data']:Path(p).mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(3)as pool:raw=sum(pool.map(query,zip(dates,dates[1:])),[])
 q={r['id']:r for r in raw if r['INSTRUME']in ['kb27','kb29']and r['FILTER']in ['B','rp']and r['PROPID']=='DDT2015B-013'}
 Path('../private/aug.json').write_text(json.dumps(sorted(q.values(),key=lambda r:r['DATE_OBS'])))
 print(Counter((r['INSTRUME'],r['FILTER'])for r in q.values()))
if __name__=='__main__':main()
