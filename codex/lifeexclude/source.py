import requests,json,hashlib,csv,concurrent.futures
from pathlib import Path
from astropy.io import fits
import numpy as np
import xml.etree.ElementTree as ET
from astropy.coordinates import SkyCoord
root=Path('../../lifeperiod/data')
def names(p):
 u='https://stpubdata.s3.us-east-1.amazonaws.com/'
 r=requests.get(u,params={'list-type':2,'prefix':p,'max-keys':1000},timeout=45);r.raise_for_status()
 return [i.text for i in ET.fromstring(r.content).findall('.//{*}Key')]
def query():
 q="SELECT TOP 2000 obs_id,target_name,s_ra,s_dec,access_url FROM ivoa.obscore WHERE obs_collection='Kepler' AND dataproduct_type='timeseries' AND 1=CONTAINS(POINT('ICRS',s_ra,s_dec),CIRCLE('ICRS',301.564386,44.456886,1.5))"
 r=requests.get('https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',params=dict(request='doQuery',lang='ADQL',format='csv',query=q),timeout=75);print('query',r.status_code,len(r.content),r.content[:400],flush=True);r.raise_for_status();Path('mast.csv').write_bytes(r.content)
def targets():
 for pre in ['target_pixel_files','target_pixel','target_pixel_file']:
  keys=names(f'kepler/public/{pre}/0084/008462852/')
  print(pre,len(keys),keys[:2],flush=True)
  if keys:
   Path('tpf.json').write_text(json.dumps(keys,indent=1));break
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(2)as pool:out=list(pool.map(lambda fn:fn(),[targets,query]))
