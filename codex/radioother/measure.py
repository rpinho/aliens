import numpy as np,json,hashlib,re
from pathlib import Path
from itertools import permutations
df=-2.835503418452676;dt=17.986224128
f0=1926269531.25+181197313*df
x=(np.arange(16)-7.5)*dt
anchor=np.array([1412484466.7342064,1412484492.2537374,1412484512.1022613])-f0
times=np.array([0,836,1639])
d=np.r_[0,-np.arange(32,6049,4),np.arange(32,6049,4)]
def load():
 h=json.loads(Path('headers.json').read_text())
 y=np.load('window.npz')['y']
 assert y.shape==(12,16,16384) and np.all(np.isfinite(y)) and np.all(y>0)
 assert [t['id']for t in h]==list(range(71575,71598,2))
 catalog={u['id']:u for u in json.loads(Path('catalog.json').read_text())['data']}
 seconds=[]
 for a,p in zip(h,y):
  assert hashlib.sha256(p.tobytes()).hexdigest()==a['sha']
  hdr=a['header'];url=catalog[a['id']]['url']
  ts=int(re.search('guppi_57529_([0-9]+)_',url)[1])
  assert abs((hdr['tstart']-57529)*86400-ts)<.001
  assert hdr['tsamp']==dt and hdr['foff']*1e6==df and hdr['fch1']==1926.26953125
  seconds.append(ts-33332)
 z=y.astype(float);z-=np.median(z,-1,keepdims=True)
 z/=np.median(abs(z),-1,keepdims=True)*1.4826022185
 return np.array(seconds),z,[t['header']['source_name']for t in h]
def schedules(t):
 u=t[:,None]+x
 f=anchor[2]+(anchor[2]-anchor[1])*(u-times[2])/(times[2]-times[1])
 assert np.max(abs(f-np.polyval(np.polyfit(times[1:],anchor[1:],1),u)))<1e-7
 out=[f,np.polyval(np.polyfit(times,anchor,1),u),np.polyval(np.polyfit(times,anchor,2),u),anchor[0]+.051*u,f-df,f+df]
 return [(np.rint(p/df).astype(int)+8192)for p in out]
def aperture(z,k,w=3,disp=d):
 ix=k[:,:,None]+disp
 assert ix.min()>=w//2 and ix.max()<z.shape[-1]-w//2
 return sum(z[np.arange(len(z))[:,None,None],np.arange(16)[None,:,None],ix+i]for i in range(-(w//2),w//2+1))
def scale(a):
 b=a[...,1:];med=np.median(b,-1,keepdims=True)
 return (a-med)/(np.median(abs(b-med),-1,keepdims=True)*1.4826022185)
def summary(row):
 a=row.sum(-2)
 v=a.sum(-2)
 ge=(v[...,1:]>=v[...,0,None]).sum(-1)
 score=scale(v)[...,0]
 votes=(scale(a)[...,0]>0).sum(-1)
 passed=(score>4)&(ge<=.005*(v.shape[-1]-1))&(votes>=4)
 return score,ge,votes,passed
def preflight():
 rng=np.random.default_rng(713)
 hits=np.zeros(3,int)
 for _ in range(64):
  z=rng.normal(size=(64,6,16,64))*np.sqrt(3)
  hits[0]+=sum(summary(z)[3])
  z[:,:,:,0]+=2
  hits[1]+=sum(summary(z)[3])
  ix=rng.integers(1,64,(64,6,16,1))
  hits[2]+=sum(summary(np.take_along_axis(z,(np.arange(64)+ix)%64,axis=-1))[3])
 print('4096 white noise planted scrambled',hits)
 assert hits[1]>4000 and max(hits[0],hits[2])<10
def score(z,k,w,tag):
 a=aperture(z,k,w)
 s,n,v,g=summary(a)
 co=np.array([aperture(z,np.tile(row,(6,1)),w,np.array([0])).sum((1,2))for row in k])
 val=np.array([co[list(order),np.arange(6)].sum()for order in permutations(range(6))])
 rank=(val>=val[0]).sum()
 print(tag,w,'score, stronger shifts, votes, clock rank, pass',round(float(s),5),n,v,rank,bool(g and rank<=3))
 if tag=='lastpair'and w==3:
  print('scan scores',scale(a.sum(1))[:,0].round(4))
  wins=(a[:,:,0,None]>a[:,:,1:]).mean((0,1))
  print('mean row win fraction',round(wins.mean(),6),'displacements winning half or more',sum(wins<=.5))
  c=a.sum(1);b=c.sum(0)
  med=np.median(b[1:]);den=1.4826022185*np.median(abs(b[1:]-med))
  for strength in [.5,1,2]:
   plus=b[1:]+96*strength
   passed=((plus-med)/den>4)&(plus>np.sort(b[1:])[-16])&(((c[:,1:]+16*strength)>np.median(c[:,1:],axis=1)[:,None]).sum(0)>=4)
   print('injection',strength,'power screen only',sum(passed))
def secondary(t,z,k,names):
 # ±256 bins around predicted midpoint, 24 disjoint comparison bands
 centers=8192+np.rint((anchor[2]+(anchor[2]-anchor[1])*(t-times[2])/803)/df).astype(int)
 base=centers[:,None,None]+560*np.arange(-12,13)[None,:,None]+np.arange(-256,257)
 peaks=np.full((12,25),-np.inf);freq=peaks.copy();slope=peaks.copy()
 for rate in np.arange(-20,21)*.01:
  offs=np.rint(rate*x/df).astype(int)
  assert (base.min()+offs.min()>=0)and(base.max()+offs.max()<16384)
  tot=sum(z[np.arange(12)[:,None,None],j,base+f]for j,f in enumerate(offs))/4
  a=tot.max(2);mask=a>peaks
  peaks[mask]=a[mask];freq[mask]=(tot.argmax(2)-256+centers[:,None])[mask];slope[mask]=rate
 for j in range(12):
  print(j+9,names[j],'peak relative Hz, drift, score, block rank',round((freq[j,12]-8192)*df,3),round(slope[j,12],3),round(peaks[j,12],3),sum(peaks[j]>=peaks[j,12]))
 wins=(peaks>=peaks[:,12,None]).sum(1)==1
 err=np.empty_like(freq)
 for j in [0,1]:
  ix=np.arange(j,12,2);other=np.arange(1-j,12,2)
  pred=np.polynomial.polynomial.polyval(t[other],np.polynomial.polynomial.polyfit(t[ix],freq[ix]-8192,3)).T
  err[other]=abs(freq[other]-8192-pred)
 a=(peaks==peaks.max(1,keepdims=True))
 success=(a[:6].sum(0)>=4)&(a[6:].sum(0)>=4)&(err.max(0)<=2)
 for j in np.flatnonzero(success):print('secondary qualifying displacement',560*(j-12),'relative Hz',((freq[:,j]-8192+560*(j-12))*df).round(2),'max error',round(err[:,j].max(),5),'peak scores',peaks[:,j].round(2))
 print('central wins each half, max error, pass, control passes',wins[:6].sum(),wins[6:].sum(),round(err[:,12].max(),4),success[12],success.sum()-int(success[12]))
if __name__=='__main__':
 preflight()
 t,z,names=load();sch=schedules(t)
 print('elapsed s',t,'primary bin relative',sch[0][:,7]-8192)
 for sl in [slice(0,6),slice(6,12)]:
  print('scans',names[sl])
  for label,k in zip(['lastpair','linear','quadratic','published','minus1','plus1'],sch):
   for w in ([3,1,5]if label=='lastpair' else [3]):score(z[sl],k[sl],w,label)
 secondary(t,z,sch[0],names)
