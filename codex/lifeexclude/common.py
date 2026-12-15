from pathlib import Path
import numpy as np
import warnings,csv,json
warnings.filterwarnings('ignore',category=RuntimeWarning)
u=np.load('ensemble.npz')
ids=u['id'];channels=u['ch'];dist=u['dist'];mag=u['mag']
cad=u['cad'];t=u['t'];y=u['y'].astype(float);field=u['fields']
sap,pdc,quality,bg,cx,cy,mx,my,err=y.transpose(1,0,2)
quality=quality.astype(int);flag=(quality&256)!=0
target=0
C=2458730.164-2*1367.8-2454833
half=(21/24+.020433598)/2
env=np.abs(t-C)<half
intervals=[(49319,49423),(49544,49589),(51465,51685)]
blocks=[(cad>=a)&(cad<=b)for a,b in intervals]
manual=np.any(blocks,axis=0)
def write(fn,rows):
 with open(fn,'w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:(f'{v:.10g}'if isinstance(v,(float,np.floating))else v)for k,v in r.items()})
def mad(x,axis=None):
 return 1.4826*np.nanmedian(abs(x-np.nanmedian(x,axis=axis,keepdims=True)),axis=axis)
def pixel_sums():
 f=np.load('pixels.npz');cal=f['cal'].astype(float);raw=f['raw'].astype(float)
 py,px=np.mgrid[:11,:11];cx,cy=f['xy']
 ap=(f['ap']&2)>0;core=(np.hypot(px-cx,py-cy)<1.7)&(f['ap']>0);out=(np.hypot(px-cx,py-cy)>4)&(f['ap']>0)
 sums={}
 for tag,w in [('SAP',ap),('core',core)]:
  sums['cal'+tag]=cal[:,w].sum(axis=1)
  raw[raw<=0]=np.nan
  sums['raw'+tag]=raw[:,w].sum(axis=1)-np.nanmedian(raw[:,out],axis=1)*w.sum()
  sums['rawUnsub'+tag]=raw[:,w].sum(axis=1)
 sums['cosmic']=np.isfinite(f['cosmic'][:,ap]).sum(axis=1)
 return sums
