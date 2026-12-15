from fitlib import *
from pathlib import Path
import sys,json,hashlib
folder=Path(sys.argv[1])if len(sys.argv)>1 else Path('../private')
target=T+1035.11
def write(fn,rows):
 with open(fn,'w')as fp:
  w=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for row in rows:w.writerow({k:f'{v:.12f}'if isinstance(v,(np.floating,float))else v for k,v in row.items()})
def patrol():
 a=list(csv.DictReader(r for r in open(folder/'patrol.csv') if not r.startswith('#')))
 assert len(a)==3982
 p=np.array([float(q['bjd'])for q in a])
 ok=np.array([q['quality']=='0' and q['detected']=='1' for q in a])
 return a,p,ok
def shift(epoch):
 t=Time(epoch,format='jd',scale='utc',location=EarthLocation.from_geocentric(0,0,0,unit='m'))
 for _ in range(3):t=t+(epoch-bjd(t.jd))*u.d
 assert np.max(abs(bjd(t.jd)-epoch))<1e-8
 return t.utc.isot
