from pathlib import Path
import requests,concurrent.futures,json,hashlib
products={'Z':424,'Y':409,'J':405,'H':398,'Ks':418,'J1':388,'J2':413,'J3':386,'J4':428}
def get(row):
 label,n=row
 file=Path('../cache')/(label+'.fits')
 url='https://dataportal.eso.org/dataPortal/soda/sync'
 params=dict(ID=f'ivo://eso.org/ID?ADP.2020-03-02T18:38:39.{n}',CIRCLE='225.88119570 0.13643149 0.075')
 if not file.exists():
  for i in range(2):
   try:
    r=requests.get(url,params=params,timeout=80)
    if not r.content.startswith(b'SIMPLE'):raise ValueError((r.status_code,r.content[:120]))
    file.write_bytes(r.content);break
   except Exception as exc:print(label,exc,flush=True)
 if not file.exists():return {'label':label,'error':'unavailable'}
 b=file.read_bytes()
 print(label,len(b),flush=True)
 return dict(label=label,url=requests.Request('GET',url,params=params).prepare().url,size=len(b),sha=hashlib.sha256(b).hexdigest())
if __name__=='__main__':
 Path('../cache').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(3) as pool:out=list(pool.map(get,products.items()))
 Path('archive.json').write_text(json.dumps(out,indent=1))
