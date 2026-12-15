from common import *
from astropy.io import fits
from astropy.wcs import WCS
import sys,hashlib,concurrent.futures
def get(r):
 i=r['kepid'];j=np.flatnonzero(ids==i)[0]
 p=base/f'p{i}.fits.gz'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha']
 with fits.open(p)as f:
  h=f[0].header;d=f[1].data
  assert h['KEPLERID']==i and h['QUARTER']==12 and np.array_equal(cad,d['CADENCENO'])
  assert np.array_equal(d['QUALITY'],quality[j])
  x0,y0=WCS(f[2].header).all_world2pix([[h['RA_OBJ'],h['DEC_OBJ']]],0)[0]
  keep=f[2].data>0
  y,x=np.indices(keep.shape)
  core=keep&(np.hypot(x-x0,y-y0)<1.7)
  opt=(f[2].data&2)>0
  outer=keep&~opt
  cal=d['FLUX'].astype(float);raw=d['RAW_CNTS'].astype(float);raw[raw<=0]=np.nan
  assert core.sum()>0 and outer.sum()>0
  sky=np.nanmedian(raw[:,outer],axis=1)
  result=[]
  for a in [opt,core]:
   result.append(cal[:,a].sum(axis=1))
   result.append(raw[:,a].sum(axis=1)-sky*a.sum())
   result.append(raw[:,a].sum(axis=1))
  return j,np.stack(result)
if __name__=='__main__':
 base=Path(sys.argv[1])
 rows=[r for r in json.load(open('pfiles.json'))if 'error'not in r]
 with concurrent.futures.ThreadPoolExecutor(3)as pool:z=list(pool.map(get,rows))
 # Apply identical background for target and comparison direct products, including all non-aperture collected pixels.
 f=np.load('pixels.npz')
 opt=(f['ap']&2)>0;outer=(f['ap']>0)&~opt
 py,px=np.mgrid[:11,:11]
 x0,y0=f['xy'];core=(np.hypot(px-x0,py-y0)<1.7)&(f['ap']>0)
 raw=f['raw'].astype(float);raw[raw<=0]=np.nan;sky=np.nanmedian(raw[:,outer],axis=1)
 target=[]
 for a in [opt,core]:
  target.append(f['cal'][:,a].astype(float).sum(axis=1))
  target.append(raw[:,a].sum(axis=1)-sky*a.sum());target.append(raw[:,a].sum(axis=1))
 z.insert(0,(0,np.stack(target)))
 np.savez_compressed('matched.npz',i=[v[0]for v in z],v=np.stack([v[1]for v in z]))
