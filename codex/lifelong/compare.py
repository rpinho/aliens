from mapfield import *
import hashlib,json,sys
def get(i):
 row=next(r for r in csv.DictReader(open('mosaic.csv'))if r['filter']==i)
 url='https://nasa-irsa-euclid-dr1.s3.amazonaws.com/dr1/MER/102048111/'+row['instrument_name']+'/'+row['file_name']
 def fetch(start,n):
  p=Path(f'../data/{i}-{start}-{n}.bin')
  if not p.exists():
   q=urllib.request.Request(url,headers={'Range':f'bytes={start}-{start+n-1}'})
   with urllib.request.urlopen(q,timeout=60)as r:
    assert r.status==206 and r.headers['Content-Range'].startswith(f'bytes {start}-{start+n-1}/')
    b=r.read();assert len(b)==n;p.write_bytes(b)
  d=p.read_bytes()
  return d,dict(start=start,n=n,sha=hashlib.sha256(d).hexdigest())
 buf,head=fetch(0,14400)
 h=fits.Header.fromstring(buf,sep='')
 assert h['FILTER']==i and h['NAXIS1']==19200 and h['BITPIX']==-32
 x,y=WCS(h).all_world2pix(78.4438324,-25.186575,0)
 j=round(float(y))-35
 _,image=fetch(len(h.tostring())+76800*j,71*76800)
 return dict(band=i,url=url,hdr=head,image=image)
def check(d):
 for row in json.load(open('mirror.json')):
  i=row['band']
  def read(m):
   data=(Path(d)/f"{i}-{m['start']}-{m['n']}.bin").read_bytes()
   assert hashlib.sha256(data).hexdigest()==m['sha']
   return data
  h=fits.Header.fromstring(read(row['hdr']),sep='')
  x,y=WCS(h).all_world2pix(78.4438324,-25.186575,0)
  z=np.frombuffer(read(row['image']),dtype='>f4').reshape(71,19200)[:,round(float(x))-35:round(float(x))+36]
  a=np.load('stamps.npz')
  assert np.array_equal(z,a[i][0])
  print(i,'identical target pixels',z.size)
if __name__=='__main__':
 if len(sys.argv)==1:
  with concurrent.futures.ThreadPoolExecutor(2)as pool:out=list(pool.map(get,['VIS','NIR_H','NIR_J','NIR_Y']))
  Path('mirror.json').write_text(json.dumps(out,indent=1))
 check(sys.argv[1]if len(sys.argv)>1 else '../data')
