from pathlib import Path
import requests,json
for label,mjd in [('June',57928.909),('July',57950.839)]:
 p=Path('near'+label+'.json')
 if not p.exists():
  r=requests.get('https://seti.berkeley.edu/opendata/api/query-files',params={'target':'%','limit':500,'telescopes':'parkes','file-types':'hdf5','grades':'fine','time-start':mjd-.1,'time-end':mjd+.1},timeout=60)
  r.raise_for_status();p.write_text(json.dumps(r.json(),indent=2)+'\n')
 rows=json.loads(p.read_text())['data']
 print(label,len(rows))
 for d in sorted(rows,key=lambda a:a["mjd"]):
  if d['url'].endswith('_fine.h5') and abs(d['center_freq']-3427.507728)<350:print(d['target'],round(d['mjd'],5),d['ra'],d['decl'])
