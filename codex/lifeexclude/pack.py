from source import *
from astropy.wcs import WCS
import warnings,sys
warnings.filterwarnings('ignore',category=RuntimeWarning)
def pack(base,old):
 y=[];names=['SAP_FLUX','PDCSAP_FLUX','SAP_QUALITY','SAP_BKG','POS_CORR1','POS_CORR2','MOM_CENTR1','MOM_CENTR2','SAP_FLUX_ERR']
 ids=[];ch=[];mag=[];dist=[]
 rows=json.load(open('files.json'))
 for r in rows:
  if 'error'in r:continue
  i=int(r['kepid']);p=(old if i==8462852 else base)/r['url'].split('/')[-1]
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha']
  with fits.open(p)as f:
   h=f[0].header;assert h['KEPLERID']==i and h['QUARTER']==12
   d=f[1].data
   if not ids:
    assert i==8462852 and h['CHANNEL']==56 and f[1].header['BJDREFI']==2454833
    cad=d['CADENCENO'].copy();t=d['TIME'].copy()
   assert np.array_equal(cad,d['CADENCENO'])
   y.append(np.stack([d[k].copy() for k in names]).astype(np.float32))
   ids.append(i);ch.append(h['CHANNEL']);dist.append(r['distance']);mag.append(h['KEPMAG'])
 np.savez_compressed('ensemble.npz',id=ids,ch=ch,mag=mag,dist=dist,cad=cad,t=t,y=np.stack(y),fields=names)
 p=base/'target.fits.gz'
 assert hashlib.sha256(p.read_bytes()).hexdigest()==json.load(open('target.json'))['sha']
 with fits.open(p)as f:
  assert f[0].header['KEPLERID']==8462852 and f[0].header['QUARTER']==12
  d=f[1].data
  assert np.array_equal(d['CADENCENO'],cad)
  xy=WCS(f[2].header).all_world2pix([[301.564386,44.456886]],0)[0]
  np.savez_compressed('pixels.npz',xy=xy,flags=d['QUALITY'],ap=f[2].data,cal=d['FLUX'],raw=d['RAW_CNTS'],cosmic=d['COSMIC_RAYS'],shift=np.stack([d['POS_CORR1'],d['POS_CORR2']]).T)
if __name__=='__main__':pack(Path(sys.argv[1]),Path(sys.argv[2]))
