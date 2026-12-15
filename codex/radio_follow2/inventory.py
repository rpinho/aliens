from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests,json
targets=['HIP113368','FOMALHAUT','HIP62207','HIP99572','HIP100064']
def fetch(key):
 p=Path(key+'.json')
 if not p.exists():
  r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params=dict(target=key,limit=2000),timeout=60)
  print(key,r.status_code,len(r.content),r.text[:100],flush=True)
  r.raise_for_status();p.write_text(json.dumps(r.json(),indent=2)+'\n')
with ThreadPoolExecutor(3)as pool:list(pool.map(fetch,targets))
