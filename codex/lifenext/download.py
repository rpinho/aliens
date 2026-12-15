from lcoall import *
def get(row):
 p=Path('../data')/(str(row['id'])+'.fits.fz')
 for trial in range(3):
  try:
   if not p.exists():
    with requests.get(row['url'],timeout=75)as r:
     assert r.status_code==200 and r.content.startswith(b'SIMPLE')
     p.write_bytes(r.content)
   b=p.read_bytes()
   print(row['id'],len(b),flush=True)
   return dict(id=row['id'],size=len(b),sha=hashlib.sha256(b).hexdigest())
  except Exception as e:print(row['id'],type(e).__name__,flush=True)
 return dict(id=row['id'],error='unavailable')
if __name__=='__main__':
 Path('../data').mkdir(exist_ok=True)
 a=json.load(open('../allobs.json'))+json.load(open('../extra.json'))
 selected=[i for i in a if i['INSTRUME']=='sq46']
 with concurrent.futures.ThreadPoolExecutor(4)as pool:out=list(pool.map(get,selected))
 Path('dl.json').write_text(json.dumps(out,indent=1))
