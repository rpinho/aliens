from input import *
from astropy.table import Table
from astropy.io import fits
import requests,gzip,shutil,time
from concurrent.futures import ThreadPoolExecutor
def get(p,url,params=None):
 if not p.exists():
  for n in range(3):
   try:
    z=requests.get(url,params=params,timeout=80);z.raise_for_status()
    raw=gzip.decompress(z.content)if z.content[:2]==bytes([31,139])else z.content
    if not raw.startswith(b'SIMPLE'):raise ValueError(z.text[:100])
    p.write_bytes(raw);break
   except Exception:
    if n==2:raise
    time.sleep(2)
 return hashlib.sha256(p.read_bytes()).hexdigest()
def ir():
 grid=[q for rr in ['dr1','qr3'] for q in read('spherex_'+rr+'.csv')if q['energy_bandpassname']=='SPHEREx-D3']
 used={r['obs_id']for r in json.load(open('longer.json'))if r['d']==3}
 idx=json.load(open('d6.json'))
 raws=[]
 for q in read('long_object.csv'):
  t=float(q['mjd'])
  if 61000<=t<61200 or q['detector']!='6'or not 4.67<=float(q['wavelength'])<=5.00:continue
  d=idx[int(q['frame'])-88]
  key=d['obs_id']
  if key in used:continue
  blue=next(r for r in grid if r['obs_id']==key)
  assert abs(t-float(blue['t_min'])-.00067)<.0001
  old=Path('../../ir_spectrum/outerfits',d['file']);p=folder/d['file']
  assert hashlib.sha256(old.read_bytes()).hexdigest()==d['sha256']
  shutil.copyfile(old,p)
  url=blue['access_url'];path=folder/('3_'+key+'.fits')
  sha=get(path,url,dict(center='43.548375,5.88245',size='1.07'))
  print(path.name,fits.getheader(path,'IMAGE')['L2DQAFLG'],flush=True)
  raws.extend([dict(obs_id=key,release=d['release'],mjd=float(blue['t_min']),url=url,d=3,file=path.name,sha256=sha),dict(d,d=6)])
 Path('raw.json').write_text(json.dumps(raws,indent=1))
def optical():
 a=Table.read('ztf_exposure.out',format='ascii.ipac')
 (folder/'opt').mkdir(exist_ok=True)
 rows=[]
 for q in a:
  if q['filtercode']!='zi'or q['obsjd']<2461200:continue
  fd=str(q['filefracday'])
  assert (q['field'],q['ccdid'],q['qid'],q['exptime'])==(452,9,1,30)
  name=f'ztf_{fd}_000452_zi_c09_o_q1_psfcat.fits'
  url=f'https://irsa.ipac.caltech.edu/ibe/data/ztf/products/sci/{fd[:4]}/{fd[4:8]}/{fd[8:]}/{name}'
  p=folder/'opt'/name;sha=get(p,url)
  image=name.replace('psfcat','sciimg')
  digest=get(folder/image,url.replace('psfcat','sciimg'),dict(center='43.54838,5.88244',size='0.4'))
  print(name,fits.getheader(p)['PCOLOR'],flush=True)
  rows.append(dict(t=float(q['obsjd'])-2400000.5,band='zi',name=name,url=url,sha256=sha,imsha=digest))
 Path('opt.json').write_text(json.dumps(rows,indent=1))
for name in ['i','z']:
 p=Path('pass/'+name+'.xml')
 if not p.exists():
  z=requests.get('https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=PAN-STARRS/PS1.'+name,timeout=45)
  assert b'Transmission'in z.content;p.write_bytes(z.content)
with ThreadPoolExecutor(2)as pool:list(pool.map(lambda f:f(),[ir,optical]))
