import requests,pyarrow as pa
from pathlib import Path
q="http://asassn-lb01.ifa.hawaii.edu:9006/lookup_cone/radius0.001_ra301.564386_dec44.456886"
r=requests.post(q,json=dict(catalog='master_list',cols=['asas_sn_id','ra_deg','dec_deg'],format='arrow',download=False),timeout=20)
print(r.status_code,len(r.content),r.content[:90]);Path('../asas.bin').write_bytes(r.content)
