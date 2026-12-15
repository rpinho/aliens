import requests,concurrent.futures,json,hashlib
from pathlib import Path
src={'F':(78.44374,-25.18643),'I':(144.97633,7.00774)}
services=dict(mast=('https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync','ivoa.obscore'),eso=('https://archive.eso.org/tap_obs/sync','ivoa.obscore'),irsa=('https://irsa.ipac.caltech.edu/TAP/sync','ivoa.obscore'),euclid=('https://eas.esac.esa.int/tap-server/tap/sync','ivoa.obscore'))
def get(job):
 key,name=job
 url,table=services[name]
 ra,dec=src[key]
 q=f"SELECT TOP 700 obs_collection,instrument_name,dataproduct_type,obs_id,em_min,em_max,t_min,t_max FROM {table} WHERE 1=CONTAINS(POINT('ICRS',{ra},{dec}),s_region)"
 if name=='irsa':q+=" AND obs_collection NOT IN ('WISE','SPHEREx','NEOWISE','AllWISE')"
 try:
  r=requests.get(url,params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=70)
  print(key,name,r.status_code,len(r.content),r.text[:220],flush=True)
  (Path('../cover')/(key+name+'.csv')).write_bytes(r.content)
 except Exception as e:print(e)
if __name__=='__main__':
 Path('../cover').mkdir(exist_ok=True)
 with concurrent.futures.ThreadPoolExecutor(6) as pool:list(pool.map(get,[(k,s)for k in src for s in services]))
