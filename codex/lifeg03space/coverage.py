import json,hashlib,zipfile,io,sys
from pathlib import Path
import numpy as np
T=2458730.164;l=1119.380576335828;r=1119.518023172390
def extract(folder):
 from astropy.io import fits
 times=[]
 for name in ['files','cuts']:
  for a in json.load(open(name+'.json')):
   cut='sector'in a
   fn=folder/('s%d.zip'%a['sector'] if cut else a['url'].split('/')[-1])
   data=fn.read_bytes()
   assert hashlib.sha256(data).hexdigest()==a['sha']
   if cut:
    with zipfile.ZipFile(io.BytesIO(data))as z:
     data=z.read(next(i for i in z.namelist()if i.endswith('.fits')))
   with fits.open(io.BytesIO(data))as f:
    h=f[0].header;d=f[1].data;g=f[1].header
    assert g['TIMESYS']=='TDB' and g['BJDREFF']==0
    if 'KEPLERID'in h:
     assert h['KEPLERID']==8462852
     part=-1-h['QUARTER']
    else:
     part=h['SECTOR']
     assert part==a['sector'] if cut else h['TICID']==185336364
    t=d['TIME']+g['BJDREFI']
    mask=np.isfinite(t)
    val=d['FLUX'][:,1:4,1:4].sum(axis=(1,2))if cut else d['SAP_FLUX']
    times.append(np.stack([t[mask],np.full(mask.sum(),part),np.full(mask.sum(),g['TIMEDEL']),((val>0)&np.isfinite(val))[mask]]))
 return np.hstack(times)
if len(sys.argv)>1:
 data=extract(Path(sys.argv[1]))
 if Path('window.npz').exists():assert np.array_equal(data,np.load('window.npz')['x'])
 else:np.savez_compressed('window.npz',x=data)
t,q,w,ok=np.load('window.npz')['x']
assert set(q[q>0].astype(int))=={int(z['sector'])for z in json.load(open('sector.json'))['results']}
print('sector, available BJD, finite times')
for j in sorted(set(q[q>0])):print(int(j),round(min(t[q==j]),5),round(max(t[q==j]),5),sum(q==j))
for n in range(-4,3):
 a,b=sorted((T+n*l,T+n*r))
 dist=np.maximum(a-t,t-b)-w/2-.004
 for flag,label in [(np.ones(len(t),bool),'timestamps'),(ok==1,'flux')]:
  k=flag&(dist<21/48)
  print(n,label,'overlap',sum(k),'clearance hours',round((dist[flag].min()-21/48)*24,5))
  if n==0:assert sum(k)>500
  if n in (1,2):assert not k.any()
  if n<0 and label=='flux':assert dist[flag].min()>=21/48-.00401
# Compute period widths that are unobservable for every epoch in the buffer.
v=(q<0)&(ok==1)
m=(T-3*(l+r)/2)
left=np.max((t+w/2)[v&(t<m)]);right=np.min((t-w/2)[v&(t>m)])
for h in (18,21,24):
 lo=(T+.004+h/48-right)/3;hi=(T-.004-h/48-left)/3
 print('full gap hours=',h,'days',round(lo,10),round(hi,10))
 if h==21:assert abs(lo-l-.004/3)<1e-8 and abs(hi-r+.004/3)<1e-8
# Dilate exposures and test direct versus search-sorted treatment.
rng=np.random.default_rng(28146)
for j in [15,55,-6,-7]:
 f=(q==j)&(ok==1);z=t[f];h=w[f]/2+21/48;assert len(z)>500
 p=rng.choice(z,1024);neg=rng.uniform(z.max()+1,z.max()+10,1024)
 for a,match in [(p,True),(neg,False)]:
  fast=np.searchsorted(z-h,a,'right')-np.searchsorted(z+h,a,'left')
  slow=np.array([np.count_nonzero(abs(z-x)<=h) for x in a])
  assert np.array_equal(fast,slow) and np.all((fast>0)==match)
print('4096 planted and 4096 displaced dates passed')
