from input import *
import requests
from concurrent.futures import ThreadPoolExecutor
def queries():
 pos='43.54838,5.88244'
 sco="1=CONTAINS(POINT('ICRS',43.54838,5.88244),s_region)"
 q='SELECT TOP 1000 obs_collection,instrument_name,obs_id,t_min,t_max FROM ivoa.obscore WHERE t_min<61072 AND t_max>61068 AND '+sco
 return dict(lco=('https://archive-api.lco.global/frames/',dict(start='2026-01-28',end='2026-02-01',covers='POINT(43.54838 5.88244)',limit=100,reduction_level=91,observation_type='EXPOSE')),tess=('https://mast.stsci.edu/tesscut/api/v0.1/sector',dict(ra=43.54838,dec=5.88244)),mast=('https://mast.stsci.edu/vo-tap/api/v0.1/caom/sync',dict(request='doQuery',lang='ADQL',format='csv',query=q)),irsa=('https://irsa.ipac.caltech.edu/TAP/sync',dict(request='doQuery',lang='ADQL',format='csv',query=q)),tessv3=('https://asassn-v3.ifa.hawaii.edu/v3/tess/cone',dict(ra=43.54838,dec=5.88244,r=20)),simbad=('https://simbad.cds.unistra.fr/simbad/sim-coo',{'Coord':'43.54838 5.88244','Radius':3,'Radius.unit':'arcsec','output.format':'ASCII'}))
def query(item):
 k,(u,p)=item
 f=folder/(k+'.txt')
 if f.exists():return
 try:
  z=requests.get(u,params=p,timeout=40)
  f.write_bytes(z.content)
  print(k,z.status_code,len(z.content),z.text[:185],flush=True)
 except Exception as e:print(k,type(e).__name__)
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:list(pool.map(query,queries().items()))
