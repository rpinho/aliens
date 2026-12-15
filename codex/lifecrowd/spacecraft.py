from common import *
from astropy.wcs import WCS
def pack(new,old):
 out=[];tic=[];files=[]
 for r in json.load(open('tessfiles.json')):
  if 'error' in r:continue
  i=r['tic']
  p=old/'tess15.fits' if i==185336364 else new/f'tess{i}.fits'
  assert hashlib.sha256(p.read_bytes()).hexdigest()==r['sha']
  with fits.open(p)as f:
   h=f[0].header
   assert h['CAMERA']==2 and h['CCD']==3 and h['SECTOR']==15 and h['TICID']==i
   d=f[1].data
   # Times for other stars in target's timing-system by matching spacecraft cadence.
   q=np.where(d['QUALITY']==0,1.,np.nan)
   if len(out)==0:
    assert i==185336364
    grid=d['CADENCENO'].copy()
    t=d['TIME']+2457000-T
    crowd=f[1].header['CROWDSAP'];frac=f[1].header['FLFRCSAP']
   assert np.array_equal(grid,d['CADENCENO'])
   out.append(np.stack([d[k]*q for k in ['SAP_FLUX','PDCSAP_FLUX']]))
   tic.append(i)
 np.savez_compressed('series.npz',tic=tic,t=t,y=np.array(out,dtype=np.float32),crowd=crowd,frac=frac)
 path=new/'tpf.fits'
 with fits.open(path)as f:
  d=f[1].data
  assert np.array_equal(grid,d['CADENCENO']) and f[0].header['TICID']==185336364
  xy=WCS(f[2].header).all_world2pix(pos,0)
  tsel=(np.abs(t)<2)&(d['QUALITY']==0)
  aperture=((f[2].data&2)>0)
  assert aperture.sum()==f[2].header['NPIXSAP']
  assert np.allclose(d['FLUX'][tsel][:,aperture].sum(1),out[0][0][tsel],rtol=1.e-5,equal_nan=True)
  np.savez_compressed('tpf.npz',t=t[tsel],Y=d['FLUX'][tsel],ap=aperture,xy=xy,shift=np.column_stack([d[k][tsel]for k in ['POS_CORR1','POS_CORR2']]),sha=hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':pack(Path(sys.argv[1]),Path(sys.argv[2]))
