from test import *
from scipy.ndimage import gaussian_filter
p,delta=field('VIS')
q=psf(p,0)
template=q.copy();template[rad>6]=0
c=np.round(offset[0]).astype(int)
t=np.roll(template,c,axis=(1,0))
tm=p[0][1]
def get():
 w=np.load('wide.npz')
 src=list(csv.DictReader(open('wide.csv')))
 for i,im,cp in zip(w['ids'],w['images'],w['centers']):
  m=np.stack([y+cp[1]+delta[1],x+cp[0]+delta[0]])
  valid=np.isfinite(im)&(im!=0)
  mask=map_coordinates(valid.astype(float),m,order=1)>.999
  a=map_coordinates(np.where(valid,im,0.),m,order=1).astype(float)
  bg=mask&(rad>23)&(rad<33)
  if bg.sum()<100 or mask[rad<15].sum()<70:continue
  a-=np.median(a[bg])
  yield src[i]['source_id'],a,mask
def projection(mask):
 ann=mask&(rad>=5.5)&(rad<=14.5)
 if ann.sum()<40 or ((t*mask)**2).sum()<.75*(t*t).sum():return
 weight=ann*q/((ann*q)**2).sum()
 f=mask*t/((mask*t)**2).sum()
 return weight,f
def sample(controls,apply=True):
 samples=[]
 for sid,im,m in controls:
  for k in range(4):
   a=np.rot90(im,k)
   mask=np.rot90(m,k)&(tm if apply else True)
   z=projection(mask)
   if z is None:continue
   weight,f=z
   amp=(weight*a).sum()
   if amp<=0:continue
   score=((a/amp-q)*f).sum()
   if k==0:
    independent=residual(a,mask,q)
    assert np.isclose(independent[0][35+c[1],35+c[0]],score)
   samples.append(dict(sid=sid,k=k,masked=int(not m[35,35]),amp=amp,fixed=score))
 return samples
def injection(samples,controls,apply=True):
 N=4096
 rng=np.random.default_rng(37361)
 ref={sid:(a,m)for sid,a,m in controls}
 cut=(rad<20)
 F=[];W=[];F0=[]
 for s in samples:
  mask=np.rot90(ref[s['sid']][1],s['k'])&(tm if apply else True)
  w,f=projection(mask)
  assert np.all(w[~cut]==0)and np.all(f[~cut]==0)
  F.append(f[cut]);W.append(w[cut]);F0.append((f*q).sum())
 base=np.array([s['fixed']for s in samples])
 images=[]
 for i,(a,m)in p.items():
  if i==0 or not m[rad<6].all():continue
  images.append((a*(rad<6))/a[rad<6].sum())
 assert len(images)>5
 results=[]
 for test in ['fixed','extended','disk']:
  inj=[]
  for _ in range(256):
   if test=='disk':
    phi=rng.random()*2*np.pi
    off=np.array([np.sin(phi),np.cos(phi)])*5*np.sqrt(rng.random())
   else:off=rng.uniform(-.25,.25,2)
   dx,dy=offset[0]+off
   z=images[rng.integers(len(images))]
   if test=='extended':z=gaussian_filter(z,1.5)
   inj.append(map_coordinates(z,[y[cut]+35-dy,x[cut]+35-dx],order=1))
  draw=rng.integers(len(base),size=N)
  source=rng.integers(len(inj),size=N)
  weight=(np.array(W)@np.array(inj).T)[draw,source]
  f=(np.array(F)@np.array(inj).T)[draw,source]
  f0=np.array(F0)[draw]
  for frac in [0,.003,.01,.03,.10]:
   score=(base[draw]+f0+frac*f)/(1+frac*weight)-f0
   for i in range(3):
    s=samples[draw[i]]
    a,m=ref[s['sid']]
    image=np.rot90(a,s['k']).copy()
    image[cut]+=s['amp']*frac*inj[source[i]]
    mask=np.rot90(m,s['k'])&(tm if apply else True)
    exact=residual(image,mask,q)[0][35+c[1],35+c[0]]
    assert np.isclose(score[i],exact)
   results.append(dict(target_mask=int(apply),kind=test,contrast=frac,N=N,above=int(sum(score>.0015)),rate=np.mean(score>.0015)))
 return results
if __name__=='__main__':
 controls=list(get())
 out=[];allrows=[]
 for apply in [True,False]:
  samples=sample(controls,apply)
  for s in samples:allrows.append(dict(target_mask=int(apply),**s))
  print('mask',apply,'valid',len(samples),'raw',sum(s['k']==0 for s in samples),'ge',sum(s['k']==0 and s['fixed']>.0015 for s in samples),'rotate',sum(s['fixed']>.0015 for s in samples))
  out.extend(injection(samples,controls,apply))
 write('wide_measure.csv',allrows)
 write('wide_injection.csv',out)
