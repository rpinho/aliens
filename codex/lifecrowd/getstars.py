from discover import *
from hashlib import sha256
def get(r):
 i=int(r['TICID'])
 z=f'{i:016d}'
 u='https://stpubdata.s3.us-east-1.amazonaws.com/tess/public/tid/s0015/'+'/'.join(z[j:j+4] for j in range(0,16,4))+'/tess2019226182529-s0015-'+z+'-0151-s_lc.fits'
 p=root/'data/tess15.fits'if i==185336364 else Path('../data')/f'tess{i}.fits'
 for attempt in range(3):
  try:
   if not p.exists():
    q=requests.get(u,timeout=40);q.raise_for_status();assert q.content.startswith(b'SIMPLE');p.write_bytes(q.content)
   b=p.read_bytes()
   print(i,len(b),flush=True);return dict(tic=i,url=u,sha=sha256(b).hexdigest())
  except Exception as e:print(i,type(e).__name__,flush=True)
 return dict(tic=i,url=u,error='unavailable')
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4)as pool:out=list(pool.map(get,json.load(open('tessmatch.json'))))
 Path('tessfiles.json').write_text(json.dumps(out,indent=1))
