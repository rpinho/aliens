from astrometry import *
def compress(folder):
 a=np.full((40,23,23),-1,dtype=np.int32)
 for i,r in enumerate(json.load(open('quality.json'))):
  p=Path(folder)/r['url'].rsplit('/',1)[1]
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha']
  h=fits.getheader(p);assert h['BAND']==r['b'] and abs(h['MJD_OBS']-float(z[i]['mjd']))<2e-6
  xx,yy=[round(float(z[i][k]))for k in ('x','y')]
  if min(xx,yy)<11 or max(xx,yy)>=1005:continue
  a[i]=fits.getdata(p)[yy-11:yy+12,xx-11:xx+12]
 np.savez_compressed('quality.npz',mask=a)
if len(sys.argv)>1:compress(sys.argv[1])
a=np.load('quality.npz')['mask']
print('detector masks at target center')
for i in frames(0,0):
 print(z[i]['visit'],int(a[i,11,11]),int(a[i+1,11,11]),np.sum(a[i+1,7:16,7:16]!=0))
assert (a[frames(0,0)+1]>=0).all()
im[:40,0][a!=0]=np.nan
frames.cache_clear()
print('full zero-bit 3x3 paired sets',len(frames(0,0)))
if len(frames(0,0))>=2:
 for kind in ['gaussian','empirical']:
  val=fit(0,0,3,kind)
  print(kind,round(val['east'],3),round(val['north'],3),round(val['s0'],3),round(val['s1'],3))
