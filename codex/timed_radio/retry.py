"""Replay the recovery path after timeouts, recording the final URL (the server redirects)."""
from times import *
import requests
def trial(name):
 if Path(name+'.json').exists()or Path(name+'.full').exists():return
 v=mjd(times[name])
 for span,suffix in [(.07,'.retry'),(.1,'.retry'),(.1,'.full')]:
  p=Path(name+suffix)
  if p.exists():continue
  args={'target':'%','time-start':round(v-span,5),'time-end':round(v+span,5),'limit':500,'telescopes':'gbt'}
  if suffix=='.full':
   args={'target':'%','telescopes':'gbt','limit':500,'time-start':v-span,'time-end':v+span}
  try:
   r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params=args,timeout=(5,45))
   print(name,r.status_code,len(r.content),r.url)
   r.raise_for_status()
   d=r.json();assert d['result']=='success'and len(d['data'])<500
   p.write_text(json.dumps(dict(url=r.url,data=d),indent=2))
   if span==.1:return
  except Exception as ex:print(name,str(ex)[:120])
if __name__=='__main__':
 with ThreadPoolExecutor(2)as pool:list(pool.map(trial,times))
