from discover import *
from collections import defaultdict
import hashlib
cached={r['id']:r for r in json.load(open(root/'dates.json'))} if (root/'dates.json').exists() else {}
def fetch(i):
 p=root/'data'/f'{i}.fits.fz'
 found=p.exists()
 if not found:p=Path('../data')/f'{i}.fits.fz'
 for it in range(3):
  try:
   if not p.exists():
    q=cached.get(i) if it==0 else None
    if q is None:
     r=requests.get(f'https://archive-api.lco.global/frames/{i}/',timeout=25);r.raise_for_status()
     q=r.json();assert q['id']==i
    d=requests.get(q['url'],timeout=75);d.raise_for_status();assert d.content.startswith(b'SIMPLE')
    p.write_bytes(d.content)
   b=p.read_bytes()
   print(i,found,len(b),flush=True)
   return dict(id=i,existing=found,size=len(b),sha=hashlib.sha256(b).hexdigest())
  except Exception as e:print('issue',i,type(e).__name__,flush=True)
 return dict(id=i,error='unavailable')
if __name__=='__main__':
 a=json.load(open('sequence.json'))
 with concurrent.futures.ThreadPoolExecutor(4)as pool:out=list(pool.map(fetch,[r['id'] for r in a]))
 Path('files.json').write_text(json.dumps(out,indent=1))
