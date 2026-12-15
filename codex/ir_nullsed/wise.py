from pathlib import Path
import requests
q="SELECT designation,ra,dec,w2mpro,w2sigmpro,w2snr,cc_flags,nb,ext_flg FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',43.54827286,5.88271224,0.88))=1 AND w2mpro<15"
p=Path('raw/allwise.csv')
if not p.exists():
 r=requests.get('https://irsa.ipac.caltech.edu/TAP/sync',params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=q),timeout=90)
 r.raise_for_status();assert r.content.startswith(b'designation')
 p.write_bytes(r.content)
print('allwise rows',len(p.read_text().splitlines())-1)
