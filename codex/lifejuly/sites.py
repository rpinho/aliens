from get import *
urlmap={'baa':'https://britastro.org/photdb/object_summary.php?object_id=KIC+8462852&sm_view=dates','irsa':'https://irsa.ipac.caltech.edu/ibe/search/ztf/products/sci?POS=301.56429,44.45682&WHERE=obsjd%20between%202459763.5%20and%202459767.5'}
def fetch(k):
 try:
  p=folder/(k+'.html')
  if not p.exists():
   v=requests.get(urlmap[k],timeout=35)
   print(k,v.status_code,len(v.content),flush=True)
   v.raise_for_status();p.write_bytes(v.content)
 except Exception as e:print(k,type(e).__name__,flush=True)
if __name__=='__main__':
 import concurrent.futures
 with concurrent.futures.ThreadPoolExecutor(3)as pool:list(pool.map(fetch,urlmap))
