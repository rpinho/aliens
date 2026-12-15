from pathlib import Path
import csv,requests,hashlib,json
r=next(r for r in csv.DictReader(open('tess.csv'))if 's0015' in r['obs_id'] and r['access_url'].endswith('_lc.fits'))
p=Path('../data/tess15.fits');d=requests.get(r['access_url'],timeout=50);print(d.status_code,len(d.content),d.content[:80]);d.raise_for_status();assert d.content.startswith(b'SIMPLE')
p.write_bytes(d.content);Path('tess15.json').write_text(json.dumps(dict(url=d.url.split('?')[0],archive=r['access_url'],sha=hashlib.sha256(d.content).hexdigest()),indent=1))
