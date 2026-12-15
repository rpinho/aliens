from pathlib import Path
from astropy.time import Time
from astropy.coordinates import SkyCoord,EarthLocation
from astropy.utils import iers
from astropy import units as u
import csv,json,numpy as np,warnings
iers.conf.auto_download=False
warnings.simplefilter('ignore',RuntimeWarning)
T0=2458730.164
P=[(1029.7,1031.5),(1034.5,1035.3),(1301,1303.6),(1345.640,1345.656),(1367.3,1368.3)]
B=[(2460789.5,2460793.1),(2460799.2,2460800.8),(2461332.2,2461337.3),(2461419.8,2461421.8),(2461464.8,2461466.8)]
U=[('2025-04-24T01:04','2025-04-27T14:01'),('2025-05-03T15:57','2025-05-07T06:21'),('2026-10-18T16:25','2026-10-23T18:21'),('2027-01-15T07:47:02.458','2027-01-16T08:15:50.458'),('2027-02-28T06:21','2027-03-02T06:20')]
def write(fn,rows):
 with open(fn,'w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:(f'{v:.12f}'if isinstance(v,(float,np.floating))else v)for k,v in r.items()})
