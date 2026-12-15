from search import *
import csv,re
raw=Path('../raw')
def transfer(task):
 name,url=task
 dest=raw/name
 if dest.exists():return
 try:
  src=path/url.split('/')[-1]
  if src.exists() and src.stat().st_size>10000 and (src.with_suffix('.url')).read_text().strip()==url:
   dest.write_bytes(src.read_bytes());return
  r=requests.get(url,timeout=(10,90))
  if r.ok and r.content[:2]in (b'SI',b'\x1f\x8b'):dest.write_bytes(r.content)
  print(name,r.status_code,len(r.content),flush=True)
 except Exception as ex:print(name,type(ex).__name__,flush=True)
jobs={}
for r in csv.DictReader(open('queries/field')):
 url=r['access_url']
 if url.endswith('.fits.gz'):jobs[r['obs_id']+'.fits.gz']=url
for src in path.glob('C*'):
 if '.'in src.name:continue
 url=re.search('>(https://[^<]+fits)<',src.read_text())[1]
 jobs[src.name+'.fits']=url
if __name__=='__main__':
 raw.mkdir(exist_ok=True)
 with cf.ThreadPoolExecutor(5)as pool:list(pool.map(transfer,reversed(list(jobs.items()))))
