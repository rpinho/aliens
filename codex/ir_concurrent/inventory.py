from collections import Counter
from pathlib import Path
import requests,csv
for rel in ['dr1','qr3']:
    url='https://irsa.ipac.caltech.edu/SIA'
    q=dict(COLLECTION='spherex_'+rel,POS='circle 43.548375 5.88245 0.0004',BAND='0.74e-6 1.82e-6',RESPONSEFORMAT='CSV')
    path=Path('spherex_'+rel+'.csv')
    if not path.exists():
        resp=requests.get(url,params=q,timeout=50);resp.raise_for_status()
        path.write_bytes(resp.content)
    a=list(csv.DictReader(open(path)))
    print(rel,Counter(x['energy_bandpassname'] for x in a))
