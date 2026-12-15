import requests,concurrent.futures,json,hashlib,csv
from pathlib import Path
q="SELECT TOP 100 * FROM ivoa.obscore WHERE obs_collection='TESS' AND target_name='185336364' AND dataproduct_type='timeseries'"
jobs=dict(tess=('https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',dict(request='doQuery',lang='ADQL',format='csv',query=q)),new=('https://archive-api.lco.global/frames/',dict(start='2026-09-18',end='2026-11-24',covers='POINT(301.564386 44.456886)',limit=50)),prior=('https://archive-api.lco.global/frames/',dict(start='2019-08-01',end='2019-09-30',covers='POINT(301.564386 44.456886)',limit=50)),ztf=('https://irsa.ipac.caltech.edu/cgi-bin/ZTF/nph_light_curves',dict(POS='CIRCLE 301.564386 44.456886 0.00055',FORMAT='CSV')),sector=('https://mast.stsci.edu/tesscut/api/v0.1/sector',dict(ra=301.564386,dec=44.456886)))
def one(k):
 url,par=jobs[k]
 try:
  r=requests.get(url,params=par,timeout=50)
  print(k,r.status_code,len(r.content),r.text[:100],flush=True);r.raise_for_status()
  name=k+('.csv'if k in ['tess','ztf']else '.json')
  if k in ('new','prior'):
   data=r.json();data={i:data[i]for i in ['count','next','results']}
   data['results']=[{i:q[i] for i in ['id','DATE_OBS','FILTER','OBJECT','RLEVEL','EXPTIME','FILENAME','SITEID','OBSTYPE'] if i in q}for q in data['results']]
   Path(name).write_text(json.dumps(data,indent=1))
  else:Path(name).write_bytes(r.content)
  return dict(key=k,url=r.url,file=name,status=r.status_code)
 except Exception as e:return dict(key=k,url=url,error=str(e))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4)as pool:out=list(pool.map(one,jobs))
 Path('coverage.json').write_text(json.dumps(out,indent=1))
