from pathlib import Path
import numpy as np
from astropy.io import fits
from audit import table,save
def run(raw):
 templates=[];vals=[]
 for r in table('targets'):
  l=r['line']
  hp={'8012.0':'18027','8378.4':'31402','7847.2':'9048'}[l]
  for fn in sorted(raw.glob('cframe-z*.fits.gz')):
   with fits.open(fn) as h:
    t=h['FIBERMAP'].data
    if not int(r['target']) in t['TARGETID']:continue
    exp=h[0].header['EXPID'];head=h[0].header
    vals.append(dict(line=l,exp=exp,etc_seeing=head['ETCSEENG'],seeing=head['SEEING'],file=fn.name))
 save('seeing',vals)
if __name__=='__main__':
 import sys
 run(Path(sys.argv[1]))
