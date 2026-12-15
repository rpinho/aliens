from pathlib import Path
import requests,hashlib,json,csv,concurrent.futures,sys
def frames(name):
 ids=set(r['obs_id']for r in csv.DictReader(open('archive/visits.csv')) if r['obs_id'].count('_')==2 and r['obs_collection']=='wise_'+name and 7e-6<float(r['em_min'])<8e-6)
 folder='allsky/images/4band_p1bm_frm' if name=='allsky'else 'cryo-3band/images/3band_p1bm_frm'
 for obs in sorted(ids):
  grp,scan,n=obs.split('_')
  for b in [1,3]:
   filename=f'{scan}{n}-w{b}-int-1b.fits'
   yield dict(visit=obs,b=b,file=filename,url=f'https://nasa-irsa-wise.s3.us-west-2.amazonaws.com/wise/{folder}/{grp}/{scan}/{n}/{filename}')
def get(row):
 p=Path('../data')/row['file']
 for k in range(3):
  try:
   if not p.exists():
    r=requests.get(row['url'],timeout=65);r.raise_for_status();assert r.content.startswith(b'SIMPLE')
    etag=r.headers.get('ETag','').strip('"')
    if len(etag)==32:assert hashlib.md5(r.content).hexdigest()==etag
    p.write_bytes(r.content)
   return dict(**row,sha=hashlib.sha256(p.read_bytes()).hexdigest())
  except Exception as e:print(p,e,flush=True)
 return dict(**row,error='failed')
if __name__=='__main__':
 Path('../data').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(4)as pool:
  out=list(pool.map(get,list(frames('allsky'))+list(frames('3bandcryo'))))
 Path('raw.json').write_text(json.dumps(out,indent=1))
