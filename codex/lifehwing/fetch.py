from pathlib import Path
import json,hashlib,gzip,time,requests,concurrent.futures
from astropy.io import fits
def task(r):
 p=Path('../raw')/r['file']
 for j in range(3):
  try:
   if not p.exists():
    a=requests.get(r['url'],timeout=(10,120));a.raise_for_status()
    x=gzip.decompress(a.content)if a.content[:2]==b'\x1f\x8b'else a.content
    assert x[:6]==b'SIMPLE'
    p.write_bytes(x)
   h=fits.getheader(p,'IMAGE')
   assert h['NAXIS1']==2040 and h['NAXIS2']==2040 and h['DETECTOR']==5
   print(p.name,p.stat().st_size,flush=True)
   return dict(**r,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
  except Exception as e:print(str(e)[:100],flush=True);time.sleep(3)
 raise RuntimeError(str(p))
if __name__=='__main__':
 todo=[q for q in json.load(open('planned.json'))if q['d']==5 and (60880<q['mjd']<60910 or 61240<q['mjd']<61275)]
 assert len(todo)==18
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  rows=list(pool.map(task,todo))
 Path('files.json').write_text(json.dumps(rows,indent=2)+'\n')
