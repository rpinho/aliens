from cover import *
import csv
def image(row):
 url=row['cutout_access_url']+'&POS=CIRCLE,78.44374,-25.18643,0.073'
 label=row['filter']
 dest=Path('../data')/(label+'.fits')
 if not dest.exists():
  for i in range(3):
   try:
    r=requests.get(url,timeout=100)
    print(label,r.status_code,len(r.content),r.content[:100],flush=True)
    if r.content.startswith(b'SIMPLE'):
     dest.write_bytes(r.content);break
   except Exception as err:print(err,flush=True)
 if not dest.exists():return dict(filter=label,url=url,error='no success')
 d=dest.read_bytes()
 return dict(filter=label,url=url,bytes=len(d),sha256=hashlib.sha256(d).hexdigest())
if __name__=='__main__':
 Path('../data').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(3) as pool:
  out=list(pool.map(image,[r for r in csv.DictReader(open('mosaic.csv')) if r['instrument_name'] in ('VIS','NISP')]))
 Path('manifest.json').write_text(json.dumps(out,indent=1))
