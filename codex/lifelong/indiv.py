from fetch import *
def one(x):
 i,r=x
 url=r['cutout_access_url']+'&POS=CIRCLE,78.44374,-25.18643,0.008'
 dest=Path('../data')/f'e{i}.fits'
 if not dest.exists():
  try:
   resp=requests.get(url,timeout=100)
   print(i,len(resp.content),resp.status_code,resp.content[:90],flush=True)
   if resp.content.startswith(b'SIMPLE'):dest.write_bytes(resp.content)
  except Exception as e:print(i,e)
 return dict(i=i,url=url,sha=hashlib.sha256(dest.read_bytes()).hexdigest()if dest.exists()else None)
if __name__=='__main__':
 rows=list(enumerate(csv.DictReader(open('frames.csv'))))
 with concurrent.futures.ThreadPoolExecutor(3)as pool:
  data=list(pool.map(one,[x for x in rows if x[1]['t_exptime'] in ['89.52','87.2448']]))
 Path('indiv.json').write_text(json.dumps(data,indent=1))
