"""One public query. Geometric barycentre position and velocity relative to GBT."""
from urllib.parse import urlencode
from urllib.request import urlopen
from pathlib import Path
import json
r=json.loads(Path('signal.json').read_text())
t=[s['mjd'] for tag in ['HIP54677','HIP103388'] for s in r[tag]]
# Scan midpoints are roughly 144 s after each timestamp. Sample the endpoints, too.
times=[mjd+2400000.5+dt/86400 for mjd in t for dt in [0,144,288]]
args=dict(COMMAND='0',MAKE_EPHEM='YES',OBJ_DATA='NO',EPHEM_TYPE='VECTORS',CENTER='coord@399',
 COORD_TYPE='GEODETIC',SITE_COORD='-79.839835,38.433121,0.80743',REF_PLANE='FRAME',
 REF_SYSTEM='ICRF',OUT_UNITS='KM-S',VEC_TABLE='2',VEC_CORR='NONE',CSV_FORMAT='YES',TIME_TYPE='UT',
 TLIST=' '.join(f'{t:.9f}' for t in times))
url='https://ssd.jpl.nasa.gov/api/horizons.api?format=text&'+urlencode({k:f"'{v}'" for k,v in args.items()})
Path('query.txt').write_text(url+'\n')
with urlopen(url, timeout=55) as f: data=f.read()
Path('horizons.txt').write_bytes(data)
print(len(data));print(data[:1900].decode())
