import json,requests
from pathlib import Path
p=Path('times.json')
if not p.exists():
 r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params={'target':'%','telescopes':'gbt','time-start':57522.6406,'time-end':57522.67,'limit':500},timeout=60)
 r.raise_for_status();d=r.json();assert d['result']=='success';p.write_text(json.dumps(d,indent=1))
a=sorted([r for r in json.loads(p.read_text())['data'] if r['url'].endswith('0000.h5')],key=lambda r:r['mjd'])
print([(r['id'],r['target'],r['url'].split('guppi_')[-1])for r in a])
