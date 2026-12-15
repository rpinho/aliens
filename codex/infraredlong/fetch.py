"""Optional network refresh. Run in a NEW directory with queries.json and tiles.sha256."""
import csv,io,requests,json,hashlib
from pathlib import Path
for line in open("tiles.sha256"):
 digest,file=line.split()
 if Path(file).exists():raise FileExistsError(file)
 u="https://unwise.me/data/allwise/unwise-coadds/fulldepth/044/0440p060/unwise-0440p060-"+file[:2]+"-img-m.fits"
 r=requests.get(u,timeout=120);r.raise_for_status()
 assert hashlib.sha256(r.content).hexdigest()==digest
 Path(file).write_bytes(r.content)
for name,(url,query) in json.load(open("queries.json")).items():
 p=Path(name+'.csv')
 if p.exists():raise FileExistsError(p)
 r=requests.get(url,params=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',QUERY=query),timeout=120)
 r.raise_for_status()
 assert r.content and not r.text.lstrip().startswith("<")
 p.write_bytes(r.content)
