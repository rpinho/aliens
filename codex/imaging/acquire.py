"""Fetch original Legacy Survey DECam photometry and coadds from NERSC."""
from pathlib import Path
import csv,sys,subprocess,hashlib,concurrent.futures
root='https://portal.nersc.gov/cfs/cosmo/data/legacysurvey'
targets=list(csv.DictReader(open('targets.csv')))
def items(dr,k):
 for t in targets:
  b=t['brick'];s=b[:3]
  base=f'{root}/dr{dr}/south'
  if k=='cat':
   yield f'{base}/tractor/{s}/tractor-{b}.fits'
  else:
   for band in ('griz' if dr=='10' and b!='2319p292' else 'grz'):
    yield f'{base}/coadd/{s}/{b}/legacysurvey-{b}-{k}-{band}.fits.fz'
def fetch(url):
 outdir=Path('../raw')/url.split('/')[-5 if '/tractor/' in url else -6];outdir.mkdir(parents=True,exist_ok=True)
 fn=outdir/url.split('/')[-1]
 if not fn.exists():
  try:
   subprocess.run(['curl','-fsSL','--retry','2','--max-time','150','--max-filesize','120000000','-o',str(fn)+'.tmp',url],check=True)
   Path(str(fn)+'.tmp').replace(fn)
  except subprocess.CalledProcessError:
   print('unavailable',url,flush=True);return
 print(url,fn.stat().st_size,hashlib.sha256(fn.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
 jobs=[u for k in sys.argv[2:] for u in items(sys.argv[1],k)]
 with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(fetch,jobs))
