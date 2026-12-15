from pathlib import Path
from astropy_healpix import HEALPix
from astropy import units as u
import csv,sys
D=Path(sys.argv[1])
hp=HEALPix(nside=64,order='nested')
with open(D/'results/final_candidates_stellar_final.csv') as f:
 data=[r for r in csv.DictReader(f) if r['PERSIST']=='PERSISTENT']
with open(D/'data/exposures-iron.csv') as f:
 epochs={int(r['EXPID']):r for r in csv.DictReader(f)}
with open('targets.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('target ra dec redshift line hp night exp program petal fiber cam'.split())
 for r in data:
  x,y=float(r['RA']),float(r['DEC'])
  for e in [int(r['EXPID'])]+[int(a.split(':')[0]) for a in r['OTHER'].split(';')]:
   q=epochs[e]
   w.writerow([r['TARGETID'],x,y,float(r['Z']),round(float(r['WAVE']),2),int(hp.lonlat_to_healpix(x*u.deg,y*u.deg)),q['NIGHT'],e,q['PROGRAM'],r['PETAL'],r['FIBER'],r['CAM']])
