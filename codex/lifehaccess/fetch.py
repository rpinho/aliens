import requests,concurrent.futures as cf,json,os
from pathlib import Path
R=43.548272861416415;D=5.882712238779236
sources={'eso':'https://archive.eso.org/tap_obs/sync','irsa':'https://irsa.ipac.caltech.edu/TAP/sync','keck':'https://koa.ipac.caltech.edu/TAP/sync','caom':'https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync','mast':'https://mast.stsci.edu/vo-tap/api/v0.1/caom/caom/sync'}
def tap(site,q):return(sources[site],dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q))
def queries(ra,dec,tag):
 box=f"1=INTERSECTS(s_region,CIRCLE('ICRS',{ra},{dec},0.005))"
 req={tag+'gemini':(f'https://archive.gemini.edu/jsonsummary/ra={ra}/dec={dec}/sr=300/',{}),
 tag+'mastpos':('https://mast.stsci.edu/api/v0/invoke',{'request':json.dumps(dict(service='Mast.Caom.Cone',params=dict(ra=ra,dec=dec,radius=.1),format='json',pagesize=40,page=1))})}
 for name in sources:
  req[tag+name]=tap(name,f"SELECT TOP 100 obs_collection, instrument_name, dataproduct_type, em_min, em_max, s_resolution, obs_id FROM ivoa.obscore WHERE {box}")
 req[tag+'esoraw']=tap('eso',f"SELECT TOP 100 instrument,dp_tech,filter_path,ra,dec FROM dbo.raw WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra},{dec},0.1))")
 return req
def fetch(req):
 def job(item):
  k,(url,params)=item;p=Path('../raw')/k
  u=requests.Request('GET',url,params=params).prepare().url
  if p.exists():return k,u
  try:
   r=requests.get(url,params=params,timeout=80)
   p.write_bytes(r.content)
   print(k,r.status_code,len(r.content),r.content[:90].decode('ascii',errors='replace').replace('\n',' '))
   return k,r.url
  except Exception as e:
   p.write_text(str(e));print('failure',k,str(e)[:90]);return k,u
 with cf.ThreadPoolExecutor(5)as pool:out=list(pool.map(job,req.items()))
 return dict(out)
if __name__=='__main__':
 req=queries(R,D,'t_')
 for name in ('eso','keck','irsa'):
  req['schema_'+name]=tap(name,"SELECT TOP 400 table_name FROM TAP_SCHEMA.tables")
 Path('requests.json').write_text(json.dumps(fetch(req),indent=2))
