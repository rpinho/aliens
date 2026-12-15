from pathlib import Path
import requests,json,time,hashlib,concurrent.futures as cf
from astropy.io import fits
from astropy.table import Table
import numpy as np

def jobs():
 for r in Table.read('post.tbl',format='ascii.ipac'):
  date=r['date_obs'][:7]
  if date=='2022-01':continue
  if r['qual_frame']<5 or r['saa_sep']<=5 or r['moon_sep']<=20:continue
  if not np.ma.is_masked(r['qual_scan'])and int(r['qual_scan'])<=0:continue
  for b in [2,1]:
   s=r['scan_id'];j=f"{r['frame_num']:03d}";k=r['scangrp']
   f=f'{s}{j}-w{b}-int-1b.fits'
   u=f'https://nasa-irsa-wise.s3.us-west-2.amazonaws.com/wise/postcryo/images/2band_p1bm_frm/{k}/{s}/{j}/{f}'
   yield dict(file=str(f),b=b,url=u,date=str(date),mjd=float(r['mjd_obs']),moon=float(r['moon_sep']))
def obtain(q):
 f=q['file'];p=Path('../../ir_late/images')/f
 if not p.exists():p=Path('../../lifehbridge/raw')/f
 if not p.exists():p=Path('../raw')/f
 for attempt in range(3):
  try:
   if not p.exists():
    r=requests.get(q['url'],timeout=(7,35));r.raise_for_status()
    assert r.content.startswith(b'SIMPLE')
    tag=r.headers.get('ETag','').strip('"')
    if len(tag)==32:assert hashlib.md5(r.content).hexdigest()==tag
    p.write_bytes(r.content)
   h=fits.getheader(p)
   assert h['BAND']==q['b'] and abs(h['MJD_OBS']-q['mjd'])<2.e-6
   return dict(**q,sha=hashlib.sha256(p.read_bytes()).hexdigest())
  except Exception as e:
   print(f,str(e)[:100],flush=True);time.sleep(2+attempt)
 raise RuntimeError(f)
if __name__=='__main__':
 for b in [2,1]:
  todo=sorted([q for q in jobs()if q['b']==b],key=lambda r:r['mjd'])
  print('expected',b,len(todo),flush=True)
  with cf.ThreadPoolExecutor(4)as pool:
   done=list(pool.map(obtain,todo))
  print('done',b,len(done),flush=True);Path(f'post{b}images.json').write_text(json.dumps(done,indent=2)+'\n')
