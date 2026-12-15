"""Fixed W3 sensitivity only. Treat target mask as fixed. No inference in failed bands."""
from test import *
rng=np.random.default_rng(292913)
def rotation(n):
 t=np.pi*n/18
 return np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])
def trial(b):
 p,_=field(b)
 z=psf(p,0)
 qa=z.copy();qa[rad>6]=0
 c=np.round(offset[0]).astype(int)
 assert np.array_equal(c,[-3,8])
 t=np.roll(qa,c,axis=(1,0))
 centerMask=p[0][1]
 cover=(t[centerMask]**2).sum()/(t**2).sum()
 assert abs(cover-stat(p,0,z)['cov'])<1e-7
 # Project the central amplitude through annular fitting including injected contamination.
 # Rotate controls in multiples of pi/2 to avoid blurring their PSFs.
 samples=[]
 for i in list(p)[1:]:
  a,m=p[i]
  for k in range(4):
   mm=centerMask&np.rot90(m,k)
   ann=mm&(rad>=5.5)&(rad<=14.5)
   if ann.sum()<40 or ((t*mm)**2).sum()<.7*((t*centerMask)**2).sum():continue
   q=np.rot90(a,k)
   model=np.rot90(psf(p,i),k)
   weight=ann*model/((ann*model)**2).sum()
   amp=(q*weight).sum()
   if amp<=0:continue
   f=mm*t/((mm*t)**2).sum()
   samples.append((i,((q/amp-model)*f).sum(),weight,f,(model*f).sum()))
 base=np.array([r[1]for r in samples])
 # Independent star split by index, repeat rotations within a star.
 u=np.array([r[0]for r in samples])
 train=base[u%2==0]
 val=np.where(u%2==1)[0]
 assert len(train)>=10 and len(val)>=10
 threshold=np.max(train)
 N=4096
 draw=rng.choice(val,N)
 weight=np.array([r[2].ravel()for r in samples])
 f=np.array([r[3].ravel()for r in samples])
 f0=np.array([r[4]for r in samples])
 # Introduce subpixel offsets. A separate unsaturated field-star image supplies the shape.
 images=[]
 for i,(a,m)in p.items():
  if i%2 or not m[rad<6].all()or i==0:continue
  images.append((a*(rad<6))/a[rad<6].sum())
 assert len(images)>2
 inj=[]
 for _ in range(128):
  dx,dy=offset[0]+rng.uniform(-.25,.25,2)
  q=images[rng.integers(len(images))]
  inj.append(map_coordinates(q,[y+35-dy,x+35-dx],order=1).ravel())
 inj=np.array(inj)
 source=rng.integers(0,len(inj),N)
 v=(weight@inj.T)[draw,source];s=(f@inj.T)[draw,source]
 results=[]
 for frac in [0,.003,.01,.03,.10]:
  score=(base[draw]+f0[draw]+frac*s)/(1+frac*v)-f0[draw]
  for j in range(5):
   idx=draw[j];a=base[idx];delta=inj[source[j]]*frac
   exact=(a+f0[idx]+np.dot(f[idx],delta))/(1+np.dot(weight[idx],delta))-f0[idx]
   assert abs(exact-score[j])<1e-10
  results.append(dict(band=b,retained=cover,gate=int(cover>=.75),training_stars=len(set(u[u%2==0])),validation_stars=len(set(u[val])),training_cases=len(train),validation_cases=len(val),threshold=threshold,contrast=frac,count=int(sum(score>threshold)),N=N,rate=np.mean(score>threshold)))
 return results
if __name__=='__main__':
 rows=[]
 for b in ['VIS','NIR_H','NIR_J','NIR_Y']:rows.extend(trial(b))
 write('injections.csv',rows)
