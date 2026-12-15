from acquire import *
from astropy.io import fits
import numpy as np
ranges=['010p000-015p005','225p000-230p005','230p025-235p030']
def fetch_z(region):
 url=f'{root}/dr10/south/sweep/10.1-photo-z/sweep-{region}-pz.fits'
 p=Path('../raw/dr10')/url.split('/')[-1]
 if not p.exists():
  subprocess.run(['curl','-fsSL','--retry','2','--max-time','330','--max-filesize','400000000','-o',str(p)+'.tmp',url],check=True)
  Path(str(p)+'.tmp').replace(p)
 print(url,p.stat().st_size,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
 return p
def make():
 table=[]
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  for t,p in zip(targets,pool.map(fetch_z,ranges)):
   b=t['brick'];f=fits.open(f'../raw/dr10/tractor-{b}.fits')[1].data
   s=np.hypot((f['RA']-float(t['ra']))*np.cos(np.deg2rad(float(t['dec']))),f['DEC']-float(t['dec']))*3600
   with fits.open(p) as h:
    x=h[1].data
    keep=x[(x['BRICKID']==f['BRICKID'][0])&np.isin(x['OBJID'],f['OBJID'][s<6])]
    for row in keep:
     table.append(dict(line=t['line'],**{k:row[k] for k in x.names}))
 with open('photoz.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(table[0]),lineterminator='\n');w.writeheader();w.writerows(table)
if __name__=='__main__':make()
