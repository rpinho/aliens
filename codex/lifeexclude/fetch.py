from source import *
def select():
 raw={int(r['kepid']):r for r in csv.DictReader(open('starlist.csv'))}
 a=list(raw.values())
 c=SkyCoord([float(r['ra'])for r in a],[float(r['dec'])for r in a],unit='deg')
 p=SkyCoord(301.564386,44.456886,unit='deg')
 dist=c.separation(p).deg;ang=p.position_angle(c).deg
 inner=[j for j in np.argsort(dist)if dist[j]<1 and int(a[j]['kepid'])!=8462852][:120]
 outer=[j for j in np.argsort(ang)if 1.3<dist[j]<1.6]
 outer=[outer[j]for j in np.linspace(0,len(outer)-1,40).astype(int)]
 return [dict(**a[j],distance=dist[j])for j in [list(raw).index(8462852)]+inner+outer]
def get(r):
 z=f"{int(r['kepid']):09d}"
 key=f"kepler/public/lightcurves/{z[:4]}/{z}/kplr{z}-2012088054726_llc.fits"
 u='https://stpubdata.s3.us-east-1.amazonaws.com/'+key
 path=(root if int(z)==8462852 else Path('../data'))/key.split('/')[-1]
 result=dict(**r,url=u)
 for attempt in range(3):
  try:
   if not path.exists():
    q=requests.get(u,timeout=35)
    if q.status_code==404:
     print(z,404,flush=True)
     return dict(**result,error='404')
    q.raise_for_status();assert q.content.startswith(b'SIMPLE')
    path.write_bytes(q.content)
   b=path.read_bytes()
   print(z,len(b),flush=True)
   return dict(**result,sha=hashlib.sha256(b).hexdigest())
  except Exception as e:print(type(e).__name__,flush=True)
 return dict(**result,error='unavailable')
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5)as pool:out=list(pool.map(get,select()))
 Path('files.json').write_text(json.dumps(out,indent=1))
