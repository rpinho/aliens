import requests,json
from pathlib import Path
p=Path('catalog.json')
if not p.exists():
 r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params={'target':'%','telescopes':'gbt','time-start':57514.425,'time-end':57514.535,'limit':500},timeout=60)
 r.raise_for_status();d=r.json();assert d['result']=='success';p.write_text(json.dumps(d,indent=1))
rows=sorted([a for a in json.loads(p.read_text())['data'] if a['url'].endswith('0000.h5')],key=lambda a:a['mjd'])
if __name__=='__main__':print([(a['id'],a['target'],a['url'].split('guppi_')[-1])for a in rows])
