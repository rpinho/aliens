import numpy as np,csv,ast
from pathlib import Path
from astropy.time import Time
from collections import defaultdict
from functools import lru_cache
def read(name):return list(csv.DictReader(x for x in open('inputs/'+name+'.csv') if not x.startswith('#')))
def save(name,rows):
 with open(name+'.csv','w')as f:
  z=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
  z.writeheader()
  for r in rows:z.writerow({k:f'{v:.9g}' if isinstance(v,(float,np.floating))else v for k,v in r.items()})
source=read('dr4_vari_rotation_modulation')[0]
segment=lambda name:np.array(ast.literal_eval(source['segments_'+name]))
P=float(source['best_rotation_period']);assert np.isclose(P,23.60159223774307)
T0=2455197.5+segment('model_reference_time')[-1]
end=2455197.5+segment('end_time')[-1]
A,B=segment('g_cos_term')[-1],segment('g_sin_term')[-1]
amp=np.hypot(A,B);phase=np.arctan2(B,A)/(2*np.pi)
freq=1/P
freqs=np.r_[freq,freq+1/365.25,freq-1/365.25,1/29.53059,1-freq,1+freq,1.002737909-freq,1.002737909+freq,freq*.5,freq*2,1/segment('rotation_period')[:-1]]
labels=['Gaia','year+','year-','lunar','day-','day+','sidereal-','sidereal+','half','double','seg1','seg2','seg3']
assert len(freqs)==len(labels)==13
def delta(theta):return ((theta+.5)%1)-.5
def design(t,f=freqs):
 arg=(t[:,None]-T0)*(2*np.pi*f)
 return np.stack((np.cos(arg),np.sin(arg)),axis=-1)
def groups(keys):
 _,u=np.unique(keys,return_inverse=True)
 return np.eye(max(u)+1)[u]
def ground(src,mask=False):
 ag=src=='ASASg';rows=read('patrol'if ag else 'ztf')
 g=defaultdict(list)
 for r in rows:
  if ag:
   if r['band']!='g'or r['quality']!='0'or r['detected']!='1'or not float(r['mag_err'])>0:continue
   k=r['camera']+r['field'];x=float(r['bjd'])
  else:
   if r['field']!='452'or r['catflags']!='0' or r['filtercode']!=src:continue
   k=r['field'];x=float(r['hjd'])
  g[(int(x),k)].append((x,0 if mask else float(r['mag'])))
 ks=sorted(g);time,y=np.array([np.median(g[k],axis=0) for k in ks]).T
 t=Time(time,format='jd',scale='tdb').tcb.jd
 return t,y,np.array([k for x,k in ks])
def years(t):return np.floor((t-2458970.5)/365.25).astype(int)+2020
def project(t,k,season=None):
 s=years(t) if season is None else season
 H=np.c_[groups(k),groups(s)]
 U,l,V=np.linalg.svd(H,full_matrices=False)
 U=U[:,l>1.e-7]
 def clean(x):return x-U@(U.T@x)
 # equal total weight per night, splitting among cameras
 mult=np.unique(t.astype(int),return_inverse=True,return_counts=True)
 weights=1/np.sqrt(mult[2][mult[1]])
 W=weights[:,None]
 U,l,V=np.linalg.svd(H*W,full_matrices=False);U=U[:,l>1.e-7]
 Z=design(t).reshape(len(t),-1)
 X=clean(Z*W).reshape(len(t),-1,2).transpose(1,0,2)
 inv=np.linalg.pinv(X)*weights
 Q,R=np.linalg.qr(X)
 score=Q.transpose(0,2,1)*weights
 return H,W,clean,Z,X,inv,score
def calculate(M,y):
 H,W,clean,Z,X,inv,score=M
 params=inv[0]@y
 z=score.reshape(-1,len(y))@y
 strengths=np.sum(z.reshape(len(freqs),2,-1)**2,axis=1)
 angle=np.arctan2(params[1],params[0])/(2*np.pi)
 return np.hypot(*params),delta(angle-phase),strengths
def control(src,shared=False):
 t,y,k=ground(src,True);ix=t>end;t=t[ix];k=k[ix]
 proj=project(t,k);H,W,clean,Z,X,inv,score=proj
 n=8192;rng=np.random.default_rng(6700+len(t))
 a=rng.uniform(0,2*np.pi,n)
 M=amp*np.vstack((np.cos(a),np.sin(a)))
 trial=Z[:,:2]@M
 null=rng.normal(0,.03,(len(t),n))
 if shared:null=null[np.unique(t.astype(int),return_inverse=True)[1]]
 def select(y):
  r,ph,v=calculate(proj,y)
  return (r>=.010)&(v.argmax(0)==0)
 planted=select(null+trial);neg=select(null)
 alias=rng.integers(1,len(freqs),n)
 fake=np.empty_like(null)
 for j in range(1,len(freqs)):
  idx=alias==j
  fake[:,idx]=Z[:,2*j:2*j+2]@M[:,idx]
 bad=select(null+fake)
 test=calculate(proj,Z[:,:2]@np.array([A,B]))
 assert abs(test[0]-amp)<1.e-10 and abs(test[1])<1.e-10
 assert not select(fake).any()
 rng.shuffle(trial,axis=0)
 shuffled=select(null+trial)
 print(src,len(t),len(np.unique(t.astype(int))),planted.sum(),neg.sum(),bad.sum(),shuffled.sum())
 return dict(name=src,N=len(t),nights=len(np.unique(t.astype(int))),draws=n,recovered=planted.sum(),nullfalse=neg.sum(),aliasfalse=bad.sum(),scramfalse=shuffled.sum(),passgate=int(planted.mean()>=.95 and neg.mean()<.01 and bad.mean()<.01))
if __name__=='__main__':
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(3) as pool:save("controls",list(pool.map(control,["ASASg","zg","zr"])))
 save('nights',[control('ASASg',True)])
