from gethist import *
from astropy.io import fits
import math
def pick(a):
 out=[]
 for inst in ['kb55','kb81']:
  for filt in ['gp','rp']:
   times=sorted([r for r in a if r['INSTRUME']==inst and r['FILTER']==filt],key=lambda r:r['DATE_OBS'])
   group=[]
   for r in times:
    if group and (len(group)>=4 or (dt.datetime.fromisoformat(r['DATE_OBS'])-dt.datetime.fromisoformat(group[-1]['DATE_OBS'])).total_seconds()>1200):
     out.extend([group[0],group[-1]]);group=[]
    group.append(r)
   if group:out.extend([group[0],group[-1]])
 return list({r['id']:r for r in out}.values())
def fetch(r):
 p=Path('../data')/f"{r['id']}.range"
 for i in range(3):
  try:
   def pull(start,n):
    resp=requests.get(r['url'],headers={'Range':f'bytes={start}-{start+n-1}'},timeout=35)
    assert resp.status_code==206 and resp.headers.get('Content-Range','').startswith(f'bytes {start}-{start+n-1}/')
    return resp.content
   if not p.exists():
    buf=pull(0,43200)
    h=fits.Header.fromstring(buf[2880:],sep='')
    assert h['EXTNAME']=='SCI' and h['XTENSION']=='BINTABLE'
    idx=2880+len(h.tostring())+2880*math.ceil((h['NAXIS1']*h['NAXIS2']+h['PCOUNT'])/2880)
    cat=pull(idx,20160)
    h2=fits.Header.fromstring(cat,sep='')
    assert h2['EXTNAME']=='CAT' and h2['PCOUNT']==0
    n=len(h2.tostring())+2880*math.ceil((h2['NAXIS1']*h2['NAXIS2'])/2880)
    if n>len(cat):cat+=pull(idx+len(cat),n-len(cat))
    p.write_bytes(buf+cat[:n])
   b=p.read_bytes()
   print(r['id'],len(b),flush=True)
   return dict(id=r['id'],sha=hashlib.sha256(b).hexdigest())
  except Exception as e:print(r['id'],type(e).__name__,flush=True)
 return dict(id=r['id'],error='fetch failed')
if __name__=='__main__':
 rows=pick(json.load(open('../dates.json')))
 print('total',len(rows),flush=True)
 with concurrent.futures.ThreadPoolExecutor(5)as pool:out=list(pool.map(fetch,rows))
 Path('ranges.json').write_text(json.dumps(out,indent=1))
