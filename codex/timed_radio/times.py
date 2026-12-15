import datetime as dt,json
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
times={'TIC241076290':'2020-06-28T16:07','TIC78154865':'2020-02-27T01:37','TIC409183335':'2020-11-13T12:58','TIC459942762':'2019-12-21T06:56','KOI1199':55696.1692,'KOI1372':55696.2128}
def mjd(t):return t if type(t)==float else (dt.datetime.fromisoformat(t)-dt.datetime(1858,11,17)).total_seconds()/86400
def fetch(key):
 import requests
 v=mjd(times[key]);p=Path(key+'.json')
 if not p.exists():
  u='https://seti.berkeley.edu/opendata/api/query-files'
  if Path(key+".full").exists() or Path(key+".retry").exists():return
  r=requests.get(u,params={'target':'%','telescopes':'gbt','time-start':v-.1,'time-end':v+.1,'limit':2000},timeout=50)
  r.raise_for_status();p.write_text(json.dumps(r.json(),indent=1))
 z=json.load(open(p))['data']
 print(key,len(z),sorted(set(r['target']for r in z))[:20],flush=True)
if __name__=='__main__':
 def safe(name):
  try:fetch(name)
  except Exception as ex:print(name,str(ex)[:120])
 with ThreadPoolExecutor(4)as pool:list(pool.map(safe,times))
