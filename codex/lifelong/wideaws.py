from mapfield import *
import hashlib,json,time
base='https://nasa-irsa-euclid-dr1.s3.amazonaws.com/'
v=next(r for r in csv.DictReader(open('mosaic.csv'))if r['filter']=='VIS')
url=base+'dr1/MER/102048111/VIS/'+v['file_name']
def part(job):
 start,n=job
 path=Path('../data')/f'wide-{start}-{n}.bin'
 if not path.exists():
  for attempt in range(4):
   try:
    req=urllib.request.Request(url,headers={'Range':f'bytes={start}-{start+n-1}'})
    with urllib.request.urlopen(req,timeout=90)as r:
     assert r.status==206 and r.headers['Content-Range'].startswith(f'bytes {start}-{start+n-1}/')
     data=r.read();assert len(data)==n
     path.write_bytes(data);break
   except Exception as e:print('retry',start,e,flush=True);time.sleep(.5)
 return dict(start=start,n=n,sha=hashlib.sha256(path.read_bytes()).hexdigest())
