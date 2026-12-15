from input import *
from astropy.io import fits
from astropy.wcs import WCS
from astropy import log
log.setLevel('ERROR')
for j in [1,3,5,7]:
 r=json.load(open('raw.json'))[j]
 p=folder/('full'+r['file'])
 assert p.exists()
 with fits.open(p)as f,fits.open(folder/r['file'])as sub:
  a=f['IMAGE'];b=sub['IMAGE']
  dx,dy=np.rint([a.header['CRPIX1']-b.header['CRPIX1'],a.header['CRPIX2']-b.header['CRPIX2']]).astype(int)
  ny,nx=b.data.shape
  for k in ['IMAGE','FLAGS','VARIANCE']:
   c=f[k].data[dy:dy+ny,dx:dx+nx];d=sub[k].data
   assert np.array_equal(c,d,equal_nan=True)
