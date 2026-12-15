from source import *
from astropy.io import fits
import math,threading
threads=threading.local()
def ranged(url,s,n):
 if not hasattr(threads,"session"):threads.session=requests.Session()
 r=threads.session.get(url,headers={'Range':f'bytes={s}-{s+n-1}'},timeout=30)
 assert r.status_code==206 and r.headers.get('Content-Range','').startswith(f'bytes {s}-{s+n-1}/')
 return r.content,int(r.headers.get('Content-Range').split('/')[-1])
def head(url):
 d,size=ranged(url,0,43200)
 h=fits.Header.fromstring(d[2880:],sep='')
 assert h['EXTNAME']=='SCI' and h['XTENSION']=='BINTABLE'
 idx=2880+len(h.tostring())+2880*math.ceil((h['NAXIS1']*h['NAXIS2']+h['PCOUNT'])/2880)
 return d,h,idx,size
if __name__=='__main__':
 r=next(a[0]for a in (json.load(open(f)) for f in Path('../cache').glob('*'))if a)
 d,h,i,n=head(r['url'])
 print(n,i,n-i,[(k,h.get(k))for k in 'L1FWHM SATURATE L1SKY GAIN L1ZP PIXSCALE NAXIS1 NAXIS2 L1IDFLAT EXPTIME INSTRUME DATE-OBS BLKUID'.split()])
 s,_=ranged(r['url'],i,14400)
 q=fits.Header.fromstring(s,sep='')
 print([q.get(k)for k in ['EXTNAME','NAXIS1','NAXIS2','PCOUNT']],len(q.tostring()))
def fetch(row):
 i=row['id'];p=Path('../data')/f'{i}.range'
 for attempt in range(4):
  try:
   if not p.exists():
    url=row.get('url')if attempt==0 else None
    if not url:url=requests.get(base+str(i)+'/',timeout=30).json()['url']
    buf,h,idx,size=head(url)
    b,_=ranged(url,idx,min(size-idx,720000))
    hd=fits.Header.fromstring(b[:28800],sep='')
    assert hd['EXTNAME']=='CAT' and hd['PCOUNT']==0
    n=len(hd.tostring())+2880*math.ceil((hd['NAXIS1']*hd['NAXIS2'])/2880)
    if n>len(b):b+=ranged(url,idx+len(b),n-len(b))[0]
    assert len(b)>=n
    p.write_bytes(buf+b[:n])
   data=p.read_bytes()
   print(i,len(data),flush=True);return dict(id=i,size=len(data),sha=hashlib.sha256(data).hexdigest())
  except Exception as err:print(i,attempt,type(err).__name__,flush=True)
 return dict(id=i,error='unavailable')
