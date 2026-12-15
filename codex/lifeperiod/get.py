from observe import *
def get(url):
 p=Path('../data')/url.split('/')[-1]
 for t in range(3):
  if not p.exists():
   if '-s0015-' in url:p.write_bytes(Path('../../lifenext/data/tess15.fits').read_bytes())
   else:
    try:
     r=requests.get(url,timeout=45);r.raise_for_status();assert r.content.startswith(b'SIMPLE')
     p.write_bytes(r.content)
    except Exception as e:print(p.name,type(e).__name__);continue
  b=p.read_bytes();print(p.name,len(b),flush=True)
  return dict(url=url,sha=hashlib.sha256(b).hexdigest(),size=len(b))
 return dict(url=url,error='unavailable')
if __name__=='__main__':
 urls=sum(json.load(open('s3.json')),[])
 with concurrent.futures.ThreadPoolExecutor(4)as pool:out=list(pool.map(get,urls))
 Path('files.json').write_text(json.dumps(out,indent=1))
