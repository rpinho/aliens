from common import *
import sys,zipfile,io,hashlib
from astropy.io import fits
from astropy.wcs import WCS
def run(base):
 arr=[];info=[]
 for manifest in ['files.json','cuts.json']:
  for row in json.load(open(manifest)):
   assert 'error' not in row
   cut=manifest=='cuts.json'
   p=base/(f"s{row['sector']}.zip" if cut else row['url'].split('/')[-1])
   b=p.read_bytes()
   assert hashlib.sha256(b).hexdigest()==row['sha']
   if cut:
    z=zipfile.ZipFile(io.BytesIO(b));j=next(q for q in z.namelist() if q.endswith('.fits'));b=z.read(j)
   with fits.open(io.BytesIO(b))as f:
    h=f[1].header;d=f[1].data;main=f[0].header
    kepler='KEPLERID' in main
    assert h['TIMESYS']=='TDB'and h['BJDREFF']==0 and h['BJDREFI']==(2454833 if kepler else 2457000)
    num=main['QUARTER'if kepler else 'SECTOR'];label=('Q'if kepler else 'S')+str(num)
    if cut:
     assert num==row['sector']and '301.564386_44.456886' in j
     val=d['FLUX'][:,1:4,1:4].sum(axis=(1,2))
     sap=val;pdc=val
    else:
     assert main['KEPLERID']==8462852 if kepler else main['TICID']==185336364
     sap=d['SAP_FLUX'];pdc=d['PDCSAP_FLUX']
    q=d['SAP_QUALITY'if kepler else 'QUALITY']
    t=d['TIME']+h['BJDREFI']-T0
    z=np.isfinite(t);ok=(q==0)&(sap>0)&(pdc>0)&z
    assert np.all(np.diff(t[z])>0)
    info.append(dict(series=label,source='FFI'if cut else 'LC',start=t[z].min(),end=t[z].max(),rk=len(t),finite_time=z.sum(),finiteSAP=sum(z&(sap>0)),finitePDC=sum(z&(pdc>0)),strict=sum(ok),cadence=h['TIMEDEL']))
    arr.append(np.array([t[z],sap[z],pdc[z],q[z],np.full(z.sum(),num if kepler else 100+num),np.full(z.sum(),h['TIMEDEL'])]))
 a=np.hstack(arr);a=a[:,np.argsort(a[0])]
 assert np.all(np.diff(a[0])>0)
 np.savez_compressed('data.npz',t=a[0],sap=a[1].astype('f4'),pdc=a[2].astype('f4'),quality=a[3].astype('i4'),part=a[4].astype('i4'),exposure=a[5])
 write('exposures.csv',info)
if __name__=='__main__':run(Path(sys.argv[1]))
