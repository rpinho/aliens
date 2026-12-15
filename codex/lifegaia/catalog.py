import requests,csv,hashlib,concurrent.futures as cf
from pathlib import Path
base='https://gea.esac.esa.int/tap-server/tap/sync'
def get(q):
 name,s=q;f=Path(name+'.csv')
 if not f.exists():
  r=requests.get(base,params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=s),timeout=70)
  if r.status_code!=200 or '<html' in r.text.lower() or '<?xml' in r.text:
   print(name,r.status_code,r.text[:500]);return
  f.write_bytes(r.content)
  Path(name+'.url').write_text(r.url+'\n')
 rows=list(csv.DictReader(f.open()))
 print(name,len(rows),[k.get('source_id')for k in rows[:4]],flush=True)
def batch(q):
 with cf.ThreadPoolExecutor(3)as pool:list(pool.map(get,q))
if __name__=='__main__':
 batch([('dr'+d,"SELECT * FROM gaiadr"+d+".gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',301.564386,44.456886,0.003))")for d in '34']+[('cols',"SELECT table_name,column_name,description FROM TAP_SCHEMA.columns WHERE table_name IN ('gaiadr4.all_source_astrometry','gaiadr4.bright_source_astrometry','gaiadr4.gaia_source','gaiadr4.nss_two_body_orbit')")])
