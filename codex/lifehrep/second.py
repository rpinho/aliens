from input import *
import requests,gzip,time
from astropy.io import fits
def field():
 q="SELECT source_id,ra,dec,pmra,pmdec,parallax,ruwe,phot_g_mean_mag,bp_rp FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT(ra,dec),CIRCLE(44.79,5.45,2.86)) AND phot_g_mean_mag<16.5 AND ruwe<1.4 AND source_id != 5628404318169472"
 z=requests.get('https://gea.esac.esa.int/tap-server/tap/sync',params=dict(REQUEST='doQuery',FORMAT='CSV',LANG='ADQL',QUERY=q),timeout=100);z.raise_for_status()
 assert z.content.startswith(b'source_id,')
 Path('larger.csv').write_bytes(z.content)
 print(len(read('larger.csv')),flush=True)
def obtain():
 rows=[]
 for j,q in enumerate(json.load(open('raw.json'))):
  if j not in [1,3,5,7]:continue
  p=folder/('full'+q['file'])
  if not p.exists():
   for k in range(3):
    try:
     z=requests.get(q['url'],timeout=110);z.raise_for_status()
     x=gzip.decompress(z.content)if z.content[:2]==bytes([31,139])else z.content
     assert x.startswith(b'SIMPLE')
     p.write_bytes(x);break
    except requests.RequestException:
     time.sleep(3)
  h=fits.getheader(p,'IMAGE')
  assert h['NAXIS1']==2040 and h['NAXIS2']==2040
  rows.append(dict(q,file=p.name,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
  print(p.name,p.stat().st_size,flush=True)
 Path('far.json').write_text(json.dumps(rows,indent=1))
if __name__=='__main__':
 import concurrent.futures
 with concurrent.futures.ThreadPoolExecutor(2)as pool:list(pool.map(lambda f:f(),[field,obtain]))
