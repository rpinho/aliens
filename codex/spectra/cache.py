"""Reduce original public redshift tables to a portable position and exposure inventory."""
from pathlib import Path
from astropy.io import fits
import numpy as np,shutil
raw=Path('../raw')
def build():
 out={}
 for name in ['dark','bright','backup']:
  with fits.open(raw/('dr1_main_'+name)) as h:
   for tag,k,cols in [('t','FIBERMAP',['TARGETID','TARGET_RA','TARGET_DEC']),('e','EXP_FIBERMAP',['TARGETID','FIBER_RA','FIBER_DEC','EXPID','FIBER','FIBERSTATUS','NIGHT'])]:
    for c in cols:out[name+'_'+tag+'_'+c]=np.array(h[k].data[c])
 np.savez_compressed('position_check.npz',**out)
 Path('queries').mkdir(exist_ok=True)
 for n in ['dr17','dr18','dr19','dr18_wide','dr19_wide','dr19_all','dr19_sp','dr19_all_box','dr19_sp_box','lrs','mrs','esocov','eso_spectra','gaia','kidsq']:
  shutil.copyfile(raw/n,'queries/'+n+'.csv')
if __name__=='__main__':build()
