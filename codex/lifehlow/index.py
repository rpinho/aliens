import requests,concurrent.futures as cf
from pathlib import Path
from astropy.table import Table
def fetch(pair):
 k,u=pair
 try:
  r=requests.get(u,timeout=(12,78)); print(k,r.status_code,len(r.content),flush=True);r.raise_for_status()
  path=Path(k+'.tbl')
  if b'scan_id'in r.content:
   path.write_bytes(r.content)
   print(k,len(Table.read(path,format='ascii.ipac')),flush=True)
 except Exception as e:print(k,e,flush=True)
a='https://irsa.ipac.caltech.edu/ibe/search/wise/'
with cf.ThreadPoolExecutor(3)as pool:list(pool.map(fetch,[('post1',a+'postcryo/2band_p1bm_frm?POS=43.54827,5.88271'),('post2',a+'postcryo/2band_p1bm_frm?POS=43.54827,5.88271&WHERE=band%3D2'),('merged',a+'merge/merge_p1bm_frm?POS=43.54827,5.88271&WHERE=image_set%3D2')]))
