import csv,json,hashlib,numpy as np,sys,warnings
from astropy.io import fits
from astropy.wcs import WCS,FITSFixedWarning
from pathlib import Path
warnings.simplefilter('ignore',FITSFixedWarning)
def fetch():
 sample=list(csv.DictReader(open('sample.csv')))
 coords=np.array([[float(a['ra']),float(a['dec'])]for a in sample])
 dx=np.array([1.,0.])/3600;dy=dx[::-1]
 data={}
 for q in json.loads(Path('archive.json').read_text()):
  if 'error'in q:continue
  b=q['label'];file=Path(sys.argv[1])/(b+'.fits')
  assert hashlib.sha256(file.read_bytes()).hexdigest()==q['sha']
  with fits.open(file)as h:
   arr=h[1].data;header=h[1].header
   w=WCS(header)
   p=w.all_world2pix(coords,0)
   J=np.stack([w.all_world2pix(coords+u,0)-p for u in [dx,dy]],axis=2)
   assert np.max(abs(w.all_pix2world(p,0)-coords))<1e-6
   a=np.full((len(coords),49,49),np.nan)
   for j,(xx,yy)in enumerate(np.rint(p).astype(int)):
    if 24<=xx<arr.shape[1]-24 and 24<=yy<arr.shape[0]-24:a[j]=arr[yy-24:yy+25,xx-24:xx+25]
   print(b,header.get('FILTER'),header.get('DATE-OBS'),header.get('PSF_FWHM'),arr.shape,'on detector',sum(np.isfinite(a).all((1,2))))
   data[b]=a.astype('f4');data[b+'p']=p-np.rint(p);data[b+'J']=J
 np.savez_compressed('stamps.npz',**data)
if __name__=='__main__':fetch()
