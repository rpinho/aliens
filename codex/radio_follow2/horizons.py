"""One public query. Geometric barycentre position and velocity relative to Parkes."""
from urllib.parse import urlencode
import requests
from pathlib import Path
import json
data=json.loads(Path('headers.json').read_text())
t=[data[i]['header']['tstart'] for i in [*range(31,37),*range(48,54)]]
# start, nominal midpoint and end, including the twelve dates for sidereal tests
times=[mjd+2400000.5+dt/86400 for mjd in t for dt in [0,146.028888064,292.057776128]]
args=dict(COMMAND='0',MAKE_EPHEM='YES',OBJ_DATA='NO',EPHEM_TYPE='VECTORS',CENTER='coord@399',
 COORD_TYPE='GEODETIC',SITE_COORD='148.263514,-32.998403,0.415',REF_PLANE='FRAME',
 REF_SYSTEM='ICRF',OUT_UNITS='KM-S',VEC_TABLE='2',VEC_CORR='NONE',CSV_FORMAT='YES',TIME_TYPE='UT',
 TLIST=' '.join(f'{t:.9f}' for t in times))
url='https://ssd.jpl.nasa.gov/api/horizons.api?format=text&'+urlencode({k:f"'{v}'" for k,v in args.items()})
Path('query.txt').write_text(url+'\n')
r=requests.get(url,timeout=55);r.raise_for_status();data=r.content
Path('horizons.txt').write_bytes(data)
print(len(data));print(data[:1900].decode())
