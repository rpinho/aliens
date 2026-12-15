from pathlib import Path
import requests,concurrent.futures as cf,json
path=Path('queries');path.mkdir(exist_ok=True)
urls=dict(irsa='https://irsa.ipac.caltech.edu/TAP/sync',mast='https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',esa='https://sky.esa.int/esasky-tap/tap/sync',cadc='https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync',eso='https://archive.eso.org/tap_obs/sync',euclid='https://eas.esac.esa.int/tap-server/tap/sync')
point="1=CONTAINS(POINT('ICRS',43.548273,5.882712),s_region)"
bounds="s_ra BETWEEN 43.3 AND 43.8 AND s_dec BETWEEN 5.63 AND 6.14"
g='SELECT DISTINCT obs_collection,instrument_name FROM ivoa.obscore WHERE '
def tap(service,sql):return urls[service],dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=sql)
jobs={s:tap(s,g+point)for s in ('cadc','eso','euclid')}
jobs.update({'irsa':tap('irsa',"SELECT TOP 50 * FROM ivoa.obscore WHERE obs_collection='twomass_allsky' AND "+point),
'esa':tap('esa',"SELECT table_name FROM TAP_SCHEMA.tables WHERE table_name LIKE '%hst%' OR table_name LIKE '%ukid%' OR table_name LIKE '%vista%' OR table_name LIKE '%euclid%'"),
'mast':tap('mast',g+bounds+" AND obs_collection IN ('HST','JWST','HLA','HST_ADVANCED_PRODUCTS')"),
'gemini':('https://archive.gemini.edu/jsonsummary/ra=43.548273/dec=5.882712/radius=600',{}),
'ukirt':('https://wsa.roe.ac.uk:8080/wsa/ImageList',dict(database='UKIDSSDR11PLUS',programmeID='all',ra='43.548273',dec='5.882712',sys='J',filterID='all',frameType='stack',obsType='object',mfid='',xsize=4,ysize=4,rows=100))})
def get(q):
 name,(url,params)=q
 out=path/name
 if out.exists():return
 try:
  req=requests.get(url,params=params,timeout=(10,65))
  out.with_suffix('.url').write_text(req.url+'\n')
  print(name,req.status_code,len(req.content),req.content[:80] if not name.endswith(('fits','gz')) else 'FITS',flush=True)
  req.raise_for_status()
  out.write_bytes(req.content)
 except Exception as ex:
  print(name,str(ex)[:100]);out.with_suffix('.log').write_text(str(ex))
def fetch(tasks):
 with cf.ThreadPoolExecutor(5)as pool:list(pool.map(get,tasks.items()))
if __name__=='__main__':fetch(jobs)
