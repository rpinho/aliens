from input import *
import time,requests,gzip
from concurrent.futures import ThreadPoolExecutor
catalogs=sorted([r for r in json.load(open('opt.json'))if 61057<r['t']<61078],key=lambda r:r['t'])
def query(c):
 path=folder/c['name'].replace('psfcat','sciimg')
 if not path.exists():
  r=requests.get(c['url'].replace('psfcat','sciimg'),params=dict(center='43.54838,5.88244',size='0.4'),timeout=60)
  print(path.name,len(r.content),r.status_code,flush=True)
  if r.ok:
   raw=gzip.decompress(r.content) if r.content[:2]==bytes([31,139])else r.content
   assert raw.startswith(b'SIMPLE')
   path.write_bytes(raw)
  time.sleep(.5)
if __name__=='__main__':
 with ThreadPoolExecutor(1)as pool:list(pool.map(query,catalogs))
