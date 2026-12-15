"""Optional input reconstruction. Requires original tar and six cutouts from lifehrep."""
from shared import *
import hashlib,tarfile
from astropy.wcs import WCS
from astropy import log
log.setLevel('ERROR')
hh=next(csv.DictReader(open('catalogs/dr3.csv')))
pos=[[float(hh['ra']),float(hh['dec'])]]
data=[]
for row in json.load(open('inputs/raw.json')):
 j=int(row['obs_id'][-1]);k=row['d']
 if j==1:continue
 p=Path('../../lifehrep/private')/row['file']
 assert row['sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
 with fits.open(p) as h:
  hd=h['IMAGE'].header
  xy=WCS(hd).all_world2pix(pos,0)
  a,b=WCS(hd,key='W',fobj=h).wcs_pix2world(xy,0)[0]
  data.append(dict(d=k,frame=j,um=a,width=b))
save('inputs/bw.csv',data)
p=Path('../lab.tar')
print(hashlib.sha256(p.read_bytes()).hexdigest())
with tarfile.open(p)as tar:
 data={}
 for k in range(1,7):
  prefix=f'SubChannel68/Band{k}/'
  with tar.extractfile('FidSpecSummary/'+prefix+f'FidSpecSummary_Band{k}_SpecCh68.csv') as f:
   a=np.loadtxt(f,delimiter=',',skiprows=1)
   data[f'center{k}']=a
  for name,kind in [('MiddlePixel','Cent'),('MeanAllPixel','Allpix')]:
   v=[]
   for j in range(1,69):
    with tar.extractfile(name+'/'+prefix+f'FiducialSpec_Band{k}_SubCh{j:02d}_68_{kind}.csv') as f:
     v.append(np.loadtxt(f,delimiter=',',skiprows=1))
   data[f'{kind}{k}']=np.stack(v)
   print(k,kind,data[f'{kind}{k}'].shape,np.nanmin(v),np.nanmax(v))
np.savez_compressed('inputs/lab.npz',**data)
