from epochs import *
import xml.etree.ElementTree as ET
def verify(v):
 xml=ET.fromstring(v)
 assert xml.find('.//{*}INFO').get('value')=='OK'
 return len(xml.findall('.//{*}TR'))
def load(j):
 ra,dec=points[j]
 query=f"SELECT TOP 1000 obs_collection,obs_id,instrument_name,dataproduct_type,s_ra,s_dec,em_min,em_max FROM ivoa.obscore WHERE CONTAINS(POINT('ICRS',{ra},{dec}),s_region)=1 AND (obs_collection='HST' OR obs_collection='JWST' OR obs_collection='HLA' OR obs_collection='HAP')"
 r=requests.get(services['mast'],params=dict(request='doQuery',lang='ADQL',format='votable',query=query),timeout=80)
 print(j,r.status_code,len(r.content),r.text[-150:],flush=True);r.raise_for_status();n=verify(r.content)
 Path(f'archive/foot{j}.xml').write_bytes(r.content)
 return dict(j=j,n=n,url=r.url,sha=hashlib.sha256(r.content).hexdigest())
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3)as pool:out=list(pool.map(load,range(3)))
 Path('mast.json').write_text(json.dumps(out,indent=1))
