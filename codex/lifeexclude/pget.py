from common import *
from source import requests,hashlib,concurrent
def select():
 row={int(r['kepid']):r for r in json.load(open('files.json'))}
 order=np.argsort(abs(mag-mag[0]))
 chosen=[j for h in (0,1)for j in [i for i in order if i!=0 and ids[i]%2==h and channels[i]==56][:24]]
 return [row[ids[i]] for i in chosen]
def get(r):
 i=int(r['kepid']);p=Path(f'../data/p{i}.fits.gz')
 u=r['url'].replace('lightcurves','target_pixel_files').replace('_llc.fits','_lpd-targ.fits.gz')
 for attempt in range(3):
  try:
   if not p.exists():
    q=requests.get(u,timeout=65)
    if q.status_code==404:return dict(kepid=i,error='404',url=u)
    q.raise_for_status(); assert q.content[:2]==b'\x1f\x8b';p.write_bytes(q.content)
   b=p.read_bytes();print(i,len(b),flush=True)
   return dict(kepid=i,url=u,sha=hashlib.sha256(b).hexdigest())
  except Exception as e:print(i,type(e).__name__,flush=True)
 return dict(kepid=i,error='unavailable',url=u)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4)as pool:out=list(pool.map(get,select()))
 Path('pfiles.json').write_text(json.dumps(out,indent=1))
