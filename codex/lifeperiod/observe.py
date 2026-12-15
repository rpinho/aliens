import requests,json,csv,io,concurrent.futures,hashlib
from pathlib import Path
def listing(p):
 url='https://stpubdata.s3.us-east-1.amazonaws.com/'
 params={'list-type':2,'prefix':p,'max-keys':1000}
 r=requests.get(url,params=params,timeout=40)
 print(p,r.status_code,len(r.content),r.content[:100],flush=True)
 if r.ok:
  import xml.etree.ElementTree as ET
  keys=[i.text for i in ET.fromstring(r.content).findall('.//{*}Key')]
  return ['https://stpubdata.s3.us-east-1.amazonaws.com/'+k for k in keys if k.endswith(('llc.fits','-s_lc.fits'))]
 return []
if __name__=='__main__':
 p=['kepler/public/lightcurves/0084/008462852/']+[f'tess/public/tid/s{s:04d}/0000/0001/8533/6364/'for s in [14,15,41,54,55,75,81,82]]
 with concurrent.futures.ThreadPoolExecutor(4)as pool:out=list(pool.map(listing,p))
 print(out);Path('s3.json').write_text(json.dumps(out,indent=1))
