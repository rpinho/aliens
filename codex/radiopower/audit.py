"""Retrospective recovery with fixed row calibration and common translations."""
import hashlib, json,sys,csv
from pathlib import Path
import numpy as np
p=Path('../mlc8')
if not p.exists():p=Path('../../../outputs/alien-life/mlc8')
for name,digest in zip(['method.py','headers.json','window.npz'],[
 'f7be08f03a627cf38ce1f0f95d86dd1db15dee6e92ed04fcbf843e5a42369843',
 'e8031bd19e4271e0cb755b007b1d9515c091fe0726aefcbb0a4bd9f16ac694af',
 '6da43ae80b68cce189f08057070c1af339a7727333e969c727469400e85b9fd9']):
 assert hashlib.sha256((p/name).read_bytes()).hexdigest()==digest
sys.path.insert(0,str(p.resolve()))
import method as m
h=json.loads((p/'headers.json').read_text())
y=np.load(p/'window.npz')['y']
assert all(hashlib.sha256(a.tobytes()).hexdigest()==head['sha']for a,head in zip(y,h))
k=np.loadtxt('bins.txt',dtype='<i4').reshape(2,18,16)
assert hashlib.sha256(k.tobytes()).hexdigest()=='4703fd880c54c696de30939fa15643aa493804dfc33f376fc9a350a9e8bde1c0'
y=y.astype(float);K=k+8192
med=np.median(y,axis=2)
sig=1.4826022185*np.median(abs(y-med[:,:,None]),axis=2)
z=(y-med[:,:,None])/sig[:,:,None]
assert np.array_equal(z,m.standard(y)) and np.all(np.isfinite(y)) and np.all(y>0)
def quality():
 changed=[key for key in h[0]['header'] if len(set(str(t['header'][key]) for t in h))>1]
 assert set(changed)=={'src_raj','src_dej','source_name','tstart'}
 print('headers differ only',changed)
 print('row count, shape, nonpositive, nonfinite',len(h),y.shape,(y<=0).sum(),(~np.isfinite(y)).sum())
 print('exposure s, cadence Hz, channel Hz',16*m.dt,1/m.dt,m.df)
 for i in range(6,18):
  a=z[i,np.arange(16)[:,None],K[0,i,:,None]+np.arange(-128,129)]
  c=np.corrcoef(a[:,:-1].ravel(),a[:,1:].ravel())[0,1]
  tc=np.corrcoef(a[:-1].ravel(),a[1:].ravel())[0,1]
  print(i+27,h[i]['header']['source_name'],'median / noise percent / local MAD / adj ch / row r / max z',
    np.round([med[i].mean(),100*np.mean(sig[i]/med[i]),1.4826*np.median(abs(a-np.median(a))),c,tc,a.max()],5))
def template(u,d,raw=False):
 a=y[u[:,None,None],np.arange(16)[None,:,None],K[d,u,:,None]+np.arange(-131,132)]
 mask=np.r_[-128:-31,32:129]
 prof=a[:,:,128:135]-np.mean(a[:,:,131+mask[:,None]+np.arange(-3,4)],axis=2)
 return (prof if raw else prof/med[u,:,None]).mean(axis=(0,1))
def transfer(u,prof,w,miss=0,raw=False):
 # Offset from injected center to the accepted aperture equals -miss.
 f=prof[abs(np.arange(-3,4)+miss)<=w//2].sum()
 return f*((1 if raw else med[u])/sig[u]).sum(1)
def stats(pop,delta):
 v=pop[:,1:]
 center=np.median(v,1)
 var=v.sum(0)
 b=np.median(var);s=1.4826022185*np.median(abs(var-b))
 total=pop.sum(0)+delta.sum()
 scores=(total-b)/s
 ge=len(var)-np.searchsorted(np.sort(var),total,side='left')
 votes=3*((pop+delta[:,None])>center[:,None]).sum(0)>=2*len(pop)
 hit=(scores>4)&(ge<=15)&votes
 return scores,hit
early=np.arange(6,10);late=np.arange(14,18)
groups=[early,late]+[np.array([i])for i in late]
templates=[('on',np.r_[6,8,10],1),('off',np.r_[7,9,11],1),('transition',np.r_[12,13],0)]
def run():
 quality()
 with open('sweep.csv','w') as out:
  writer=csv.writer(out,lineterminator='\n')
  writer.writerow(['template','track','group','width','mode','amplitude','actual_score','center_injected_pass','control_pass','near_pass','at_or_below_actual','median_score'])
  for name,src,track in templates:
   frac=template(src,track);raw=template(src,track,True)
   print(name,'percent',np.round(frac*100,4),'raw',raw.round(4))
   for d in (0,1):
    for u in groups:
     for w in (1,3,5):
      pop=m.ap(z[u],k[d,u]*m.df,w)
      base=m.stats(pop)
      if w==3 and name=='transition'and len(u)>1:print('track',d,'scans',u+27,'power correlations',np.corrcoef(pop[:,1:]).round(3))
      for mode,prof,miss,unit in [('fraction',frac,0,False),('raw',raw,0,True),('clip',np.maximum(frac,0),0,False),('plus2',frac,2,False),('minus2',frac,-2,False)]:
       for amp in [0,.25,.5,1,2]:
        g=amp*transfer(u,prof,w,miss,unit)
        score,hit=stats(pop,g)
        assert amp or (abs(base[0]-score[0])<1e-7 and hit[0]==base[3])
        near=abs(m.shifts[1:])<=92
        assert near.sum()==32
        writer.writerow([name,['line','image'][d],f'{u[0]+27}-{u[-1]+27}',w,mode,amp,round(base[0],5),int(hit[0]),hit[1:].sum(),hit[1:][near].sum(),(score[1:]<=base[0]).sum(),round(np.median(score[1:]),4)])
if __name__=='__main__':run()
