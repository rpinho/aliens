import requests,json,hashlib
from pathlib import Path
base='https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync'
queries=dict(foot="CONTAINS(POINT('ICRS',225.88119570,0.13643149),s_region)=1 AND (obs_collection='HST' OR obs_collection='JWST' OR obs_collection='HLA' OR obs_collection='HAP')",box="obs_collection IN ('HST','JWST','HLA','HAP') AND s_ra BETWEEN 225.816 AND 225.946 AND s_dec BETWEEN 0.071 AND 0.202",wide="obs_collection IN ('HST','JWST') AND s_ra BETWEEN 225.681 AND 226.082 AND s_dec BETWEEN -0.064 AND 0.337")
out=[]
for name,cond in queries.items():
 q='SELECT TOP 1000 obs_collection,obs_id,instrument_name,dataproduct_type,s_ra,s_dec,em_min,em_max FROM ivoa.obscore WHERE '+cond
 r=requests.get(base,params=dict(request='doQuery',lang='ADQL',format='votable',query=q),timeout=60)
 print(name,r.status_code,len(r.content),r.text[-260:])
 if r.ok and 'obs_id' in r.text:
  Path(name+'.xml').write_bytes(r.content)
  out.append(dict(query=q,url=r.url,sha=hashlib.sha256(r.content).hexdigest()))
Path('queries.json').write_text(json.dumps(out,indent=1))
