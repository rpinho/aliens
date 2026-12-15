from certificate import *
from astropy.wcs import WCS
from astropy import log
import hashlib
log.setLevel('ERROR')
def raw():
 b=read('catalogs/dr3.csv')[0]
 sky=[[float(b['ra']),float(b['dec'])]]
 f=json.load(open('inputs/raw.json'))
 rows=[]
 for q in f:
  p=Path('../../lifehseason/private')/q['file']
  assert hashlib.sha256(p.read_bytes()).hexdigest()==q['sha256']
  with fits.open(p,memmap=True)as h:
   # no image, variance, flags or PSF data
   hd=h['IMAGE'].header
   xy=WCS(hd).all_world2pix(sky,0)
   lam,width=WCS(hd,key='W',fobj=h).wcs_pix2world(xy,0)[0]
   rows.append(dict(obs=q['obs_id'],d=q['d'],mjd=hd['MJD-AVG'],x=xy[0,0],y=xy[0,1],um=lam,width=width))
 save('inputs/centers.csv',rows)
if __name__=='__main__':raw()
