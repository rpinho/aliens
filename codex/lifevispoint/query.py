from obs import *
import requests,json
from urllib.parse import urlencode
from concurrent.futures import ThreadPoolExecutor
def query(name,q):
 u='https://archive.eso.org/tap_obs/sync?'+urlencode({'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q})
 p=Path('raw')/name
 if p.exists():return
 s={'url':u,'query':q}
 try:
  with requests.get(u,timeout=45)as r:
   s.update(status=r.status_code,mime=r.headers.get('content-type'))
   p.write_bytes(r.content)
   s['sha256']=hashlib.sha256(r.content).hexdigest()
   print(name,r.status_code,len(r.content),r.text[:240])
 except Exception as e:s['exception']=str(e)
 p.with_suffix('.json').write_text(json.dumps(s,indent=2))
if __name__=='__main__':
 with ThreadPoolExecutor(3)as e:
  futures=[e.submit(query,*z) for z in [('tables','SELECT table_name,description FROM TAP_SCHEMA.tables'),('fields',"SELECT column_name,description FROM TAP_SCHEMA.columns WHERE table_name='dbo.raw'"),('frame',"SELECT TOP 1 * FROM dbo.raw WHERE instrument='VISIR' AND mjd_obs>60605.18 AND mjd_obs<60605.2")]]
  for f in futures:f.result()
