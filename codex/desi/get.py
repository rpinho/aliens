"""Fetch the original public spectra, pipeline redshifts and sky models."""
from pathlib import Path
import hashlib, csv,sys,subprocess,concurrent.futures
base='https://data.desi.lbl.gov/public/dr1/spectro/redux/iron'
raw=Path('../raw')
def get(url):
 p=raw/url.split('/')[-1]
 if not p.exists():
  try:
   subprocess.run(['curl','-fsSL','--retry','2','--max-time','200','--max-filesize','95000000',url,'-o',str(p)+'.tmp'],check=True)
   Path(str(p)+'.tmp').replace(p)
  except subprocess.CalledProcessError:print('unavailable',url,flush=True);return
 print(p.name,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
def urls(h,cats):
 e=int(h['exp']);b=f"{base}/exposures/{h['night']}/{e:08d}"
 hp=int(h['hp'])
 for cat in cats:
  if cat in ['redrock','coadd','qso_qn','qso_mgii','emline']:
   yield f"{base}/healpix/main/{h['program']}/{hp//100}/{hp}/{cat}-main-{h['program']}-{hp}.fits"
  elif cat in ['cframe','sky','frame']:
   yield f"{b}/{cat}-{h['cam']}{h['petal']}-{e:08d}.fits.gz"
  elif cat=='spectra':
   yield f"{base}/healpix/main/{h['program']}/{hp//100}/{hp}/spectra-main-{h['program']}-{hp}.fits.gz"
  else:raise ValueError(cat)
if __name__=='__main__':
 raw.mkdir(exist_ok=True)
 with open('targets.csv') as f:src=list(csv.DictReader(f))
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  list(pool.map(get,dict.fromkeys(url for h in src for url in urls(h,sys.argv[1:]))))
