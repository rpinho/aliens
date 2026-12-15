from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import requests,hashlib,json
def query(table,cols,cond):
 q=f"SELECT designation,ra,dec,{cols} FROM {table} WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',44.79,5.45,2.86))=1 AND {cond}"
 return requests.Request('GET','https://irsa.ipac.caltech.edu/TAP/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':q,'MAXREC':200000}).prepare().url
urls={'twomass.csv':query('fp_psc','j_m,h_m,k_m,j_cmsig,h_cmsig,k_cmsig,ph_qual,cc_flg','k_m<15'),
'allwise.csv':query('allwise_p3as_psd','w1mpro,w1sigmpro,w2mpro,w2sigmpro,w2snr,cc_flags,nb,ext_flg','w2mpro<15')}
for name in ('W1','W2'):urls[name+'.xml']='https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID=WISE/WISE.'+name
def fetch(k):
 f=Path('raw',k)
 if not f.exists():
  r=requests.get(urls[k],timeout=180)
  if not r.ok:print(r.text[:400])
  r.raise_for_status()
  assert r.content.startswith(b'designation')and r.content.count(b'\n')<200000 if k.endswith('csv')else b'Transmission'in r.content
  f.write_bytes(r.content)
 print(k,len(f.read_bytes()),flush=True)
 return dict(name=k,url=urls[k],sha256=hashlib.sha256(f.read_bytes()).hexdigest())
with ThreadPoolExecutor(4) as p:rows=list(p.map(fetch,urls))
Path('acquired.json').write_text(json.dumps(rows,indent=2)+'\n')
