from direction import *
from astropy.io import fits
from astropy.wcs import WCS,FITSFixedWarning
import warnings,sys
warnings.simplefilter('ignore',FITSFixedWarning)
for b in bands:
 with fits.open(Path(sys.argv[1])/(b+'.fits'))as h:
  w=WCS(h[1].header);hdr=h[1].header if 'DATE-OBS'in h[1].header else h[0].header
  p=w.all_world2pix([[225.88119481385638,.13643171947731364],[225.8812459242979,.13677892829621371]],0)
  J=np.load('stamps.npz')[b+'J'][0]
  delta=np.linalg.norm((p[1]-p[0])-J@target)
  print(b,hdr['FILTER'],hdr['DATE-OBS'],hdr.get('OBID1'),hdr.get('OBID2'),'position discrepancy pixels',round(delta,6))
  assert delta<.001
