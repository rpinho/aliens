from pathlib import Path
import csv,json,requests
import numpy as np
from astropy.io import fits
from astropy.coordinates import SkyCoord
import concurrent.futures
root=Path('../../lifenext')
def field():
 q="SELECT source_id,ra,dec,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',301.564386,44.456886,0.225)) AND phot_g_mean_mag<19"
 r=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=70);print('Gaia',r.status_code,len(r.content),r.content[:200],flush=True);r.raise_for_status();Path('gaia.csv').write_bytes(r.content)
def tess():
 q="SELECT TOP 8000 obs_id,target_name,s_ra,s_dec,access_url FROM ivoa.obscore WHERE obs_collection='TESS' AND dataproduct_type='timeseries' AND t_min<58729.5 AND t_max>58730.5 AND 1=CONTAINS(POINT('ICRS',s_ra,s_dec),CIRCLE('ICRS',301.564386,44.456886,1))"
 r=requests.get('https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',params=dict(request='doQuery',lang='ADQL',format='csv',query=q),timeout=75);print('TESS',r.status_code,len(r.content),r.content[:200],flush=True);r.raise_for_status();Path('tess.csv').write_bytes(r.content)
def tpf():
 u=json.load(open(root/'src/tess15.json'))['url'].replace('_lc.fits','_tp.fits')
 r=requests.get(u,timeout=60);print('TPF',r.status_code,len(r.content),r.content[:100],flush=True);r.raise_for_status();Path('../data/tpf.fits').write_bytes(r.content)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  for f in pool.map(lambda fn:fn(),[field,tess,tpf]):pass
