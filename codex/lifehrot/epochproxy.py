import requests
from pathlib import Path
base='https://gea.esac.esa.int/tap-server/tap/sync'
for name in ['ap_xp_epoch','ap_rvs_epoch']:
 p=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY='select * from gaiadr4.'+name+' where source_id=5628404318169472')
 try:
  r=requests.get(base,params=p,timeout=55)
  print(r.status_code,r.url,len(r.content),r.text[:350])
  if r.ok and r.content.startswith((b'solution_',b'source_',b'transit_')):
   Path('inputs/'+name+'.csv').write_bytes(r.content)
   Path('inputs/'+name+'.url').write_text(r.url+'\n')
 except Exception as e:print(type(e).__name__,str(e))
