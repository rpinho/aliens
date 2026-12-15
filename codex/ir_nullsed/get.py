from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json,requests,time,hashlib
qry="SELECT designation,ra,dec,j_m,h_m,k_m,j_cmsig,h_cmsig,k_cmsig,ph_qual,cc_flg FROM fp_psc WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',43.54827286,5.88271224,0.88))=1 AND j_m<15.5"
files={'dust.xml':'https://irsa.ipac.caltech.edu/cgi-bin/DUST/nph-dust?locstr=43.54827286+5.88271224+eq+j2000&regSize=2',
'vega.fits':'https://ssb.stsci.edu/trds/calspec/alpha_lyr_stis_011.fits',
'twomass.csv':requests.Request('GET','https://irsa.ipac.caltech.edu/TAP/sync',params={'REQUEST':'doQuery','LANG':'ADQL','FORMAT':'csv','QUERY':qry}).prepare().url}
for band in ['GAIA/GAIA3.Gbp','GAIA/GAIA3.Grp','2MASS/2MASS.J','2MASS/2MASS.H','2MASS/2MASS.Ks']:
 files[band.split('.')[-1]+'.xml']='https://svo2.cab.inta-csic.es/theory/fps/fps.php?ID='+band
for code in ['ckp00','ckm10','ckp05']:
 for t in list(range(3500,8250,250))+[8500,9000,9500,10000,11000,12000,14000,16000,18000,20000,25000,30000]:
  leaf=f'{code}_{t}.fits'
  files[leaf]=f'https://ssb.stsci.edu/trds/grid/ck04models/{code}/{leaf}'
def get(item):
 name,url=item
 path=Path('raw',name)
 for i in range(3):
  try:
   if not path.exists():
    r=requests.get(url,timeout=85);r.raise_for_status()
    if name.endswith('.fits'):assert r.content.startswith(b'SIMPLE')
    if name.endswith('.xml'):assert b'<results status="error"' not in r.content and len(r.content)>1000
    if name.endswith('.csv'):assert r.content.startswith(b'designation')
    path.write_bytes(r.content)
   return dict(name=name,url=url,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
  except Exception as e:
   if i==2 or '404' in str(e):
    print('unavailable',name,str(e)[:100],flush=True);return dict(name=name,url=url,unavailable=True)
   time.sleep(2+i)
if __name__=='__main__':
 Path('raw').mkdir(exist_ok=True)
 with ThreadPoolExecutor(5)as pool:results=list(pool.map(get,files.items()))
 doc=json.dumps(results,indent=2)+'\n'
 if Path('inputs.json').exists():assert Path('inputs.json').read_text()==doc
 else:Path('inputs.json').write_text(doc)
