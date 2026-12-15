import csv,requests,concurrent.futures as cf
from pathlib import Path
def get(key):
 id,s=key
 tid=str(id).zfill(16)
 p=f"hlsp_tess-spoc_tess_phot_{tid}-s{s:04}_tess_v1_lc.fits"
 file=Path(f"{id}_{s}.fits")
 url=f"https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HLSP/tess-spoc/s{s:04}/target/"+"/".join(tid[i:i+4] for i in range(0,16,4))+"/"+p
 if file.exists():return
 try:
  r=requests.get(url,timeout=60)
  print(file,r.status_code,len(r.content),r.content[:18],flush=True)
  if r.content.startswith(b"SIMPLE"):file.write_bytes(r.content)
 except Exception as e:print(file,e)
sectors=[4,31,42,43,44,70,71]
if __name__=='__main__': list(cf.ThreadPoolExecutor(3).map(get,[(387517877,s) for s in sectors]))
