from pathlib import Path
import json,hashlib,concurrent.futures
def grab(row):
 import requests
 url=row['url'].replace('-int-','-msk-')+'.gz'
 p=Path('../data')/url.rsplit('/',1)[1]
 for k in range(3):
  try:
   if not p.exists():
    r=requests.get(url,timeout=30);r.raise_for_status();p.write_bytes(r.content)
   return dict(url=url,sha=hashlib.sha256(p.read_bytes()).hexdigest(),b=row['b'])
  except Exception as e:print(str(e)[:80],flush=True)
 raise ValueError(url)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4)as pool:out=list(pool.map(grab,json.load(open('raw.json'))[:40]))
 Path('quality.json').write_text(json.dumps(out,indent=1))
