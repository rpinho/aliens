from fetch import *
from header import header,File
def pool():
 for f in sorted(Path('query').glob('*.json')):
  for r in json.loads(f.read_text())['data']:
   if r['target'].upper() not in [f.stem,f.stem+'_S',f.stem+'_R','BLGCSURVEY_CBAND_'+f.stem]:continue
   if r['url'].endswith(('.0000.fil','.0000.h5','_fine.h5')):yield r
def scan(r):
 p=Path('records')/f"{r['id']}.json"
 if p.exists():return
 try:
  if r['url'].endswith('.fil'):
   f=File(r)
   z=dict(**r,fil=f.block(0,4096).hex(),reads=f.log)
  else:z=header(r)
 except Exception as e:z=dict(**r,failed=repr(e)[:150])
 p.write_text(json.dumps(z,indent=1));print(r['target'],r['id'],z.get('failed','ok'))
if __name__=='__main__':
 Path('records').mkdir(exist_ok=True)
 prior={r['url']:r for name in ('headers.json','headers11.json')for r in json.loads((Path('../../radio_follow2/deliver')/name).read_text())}
 rows=list(pool())
 for r in rows:
  if r['url'] in prior:
   j=prior[r['url']]
   assert j['id']==r['id']and j['md5sum']==r['md5sum']
   Path(f"records/{r['id']}.json").write_text(json.dumps(j,indent=1))
 with ThreadPoolExecutor(6)as workers:list(workers.map(scan,rows))
