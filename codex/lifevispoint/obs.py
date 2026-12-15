import hashlib,csv,subprocess,sys,os,io
from pathlib import Path
from astropy.io import fits
R=Path(os.environ.get('RAW','../../lifehvisir/raw'))
def manifest(kind='standard'):
 return list(csv.DictReader(open(kind+'.csv')))
def load(row):
 p=R/row['file']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['compressed_sha256']
 data=subprocess.check_output(['gzip','-dc',str(p)])
 assert hashlib.sha256(data).hexdigest()==row['fits_sha256']
 return fits.open(io.BytesIO(data))
if __name__=='__main__':
 for kind in ['standard','manifest']:
  hd=load(manifest(kind)[0])
  for ext in hd:
   h=ext.header
   print({k:h[k] for k in h if any(x in k for x in ['NAXIS','EXPTIME','CUM','RA','DEC','NOD','PC1','CDELT','CRVAL','CRPIX','CTYPE','CD1','CD2','PIXSC','PIXEL','FOFF','ROTOFF','ROTATOR','PHASE','SEQ','EXPID','EXTNAME','BUNIT','NDIT','EXPNO','CHOP']) and not any(x in k for x in ['DET ADC','CLDC','DET IRA','DET FRAME'])})
