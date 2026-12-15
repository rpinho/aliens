from observe import *
from astropy.io import fits
def one(s):
 url='https://mast.stsci.edu/tesscut/api/v0.1/astrocut'
 p=dict(ra='301.564386',dec='44.456886',x=5,y=5,units='px',sector=s)
 try:
  r=requests.get(url,params=p,timeout=150)
  print(s,r.status_code,len(r.content),r.content[:100],flush=True);r.raise_for_status()
  assert r.content.startswith(b'PK')
  Path(f'../data/s{s}.zip').write_bytes(r.content)
  return dict(sector=s,url=requests.Request('GET',url,params=p).prepare().url,sha=hashlib.sha256(r.content).hexdigest())
 except Exception as e:return dict(sector=s,error=type(e).__name__)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3)as pool:out=list(pool.map(one,[75,81,82]))
 Path('cuts.json').write_text(json.dumps(out,indent=1))
