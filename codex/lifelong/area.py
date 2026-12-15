from widecheck import *
from scipy.signal import fftconvolve
def run(seed,limits):
 rng=np.random.default_rng(seed)
 loc=(np.hypot(x-offset[0,0],y-offset[0,1])<=5)
 xy=np.stack([x[loc],y[loc]],axis=1)
 u=(rad<21)
 L=np.stack([np.roll(template,(dy,dx),axis=(0,1))[u]for dx,dy in xy])
 assert np.allclose((L*L).sum(1),(template*template).sum())
 stars=list(get())
 stars.append(('target',*p[0]))
 samples=[];masks={};N=4096
 for sid,a0,m0 in stars:
  for k in range(1 if sid=='target' else 4):
   a=np.rot90(a0,k);mask=np.rot90(m0,k)&tm
   ann=mask&(rad>=limits[0])&(rad<=limits[1])
   if ann.sum()<40:continue
   key=np.packbits(mask[u]).tobytes()
   if key not in masks:
    wt=q[ann]@q[ann]
    w=(q*ann)[u]/wt
    coverage=(L**2)@mask[u]
    f=L*mask[u]/coverage[:,None].clip(1e-10)
    masks[key]=w,coverage>.75*(template*template).sum(),f,f@q[u]
   w,ok,f,f0=masks[key]
   amp=w@a[u]
   if amp<=0 or not ok.any():continue
   base=f@(a[u]/amp)
   samples.append((sid,k,base,key))
 images=[]
 for i,(a,m)in p.items():
  if i==0 or not m[rad<6].all():continue
  images.append((a*(rad<6))/a[rad<6].sum())
 target=samples.pop()
 assert target[0]=='target'
 _,ok,_,f0=masks[target[-1]]
 real=np.where(ok,target[2]-f0,-np.inf)
 print(limits,'real',real.max(),xy[real.argmax()],ok.sum(),'of',len(xy))
 controls=np.array([np.where(masks[key][1],z-masks[key][-1],-np.inf).max() for sid,k,z,key in samples])
 direct=[i for i,(_,k,_,_)in enumerate(samples) if k==0]
 print('nulls',sum(controls[direct]>.005),len(direct),sum(controls>.005),len(controls),'maximum',controls.max(),'masks',len(masks))
 out=[]
 for broad in [False,True]:
  repeats=256
  phi=rng.random(repeats)*2*np.pi
  source=np.stack([np.cos(phi),np.sin(phi)],1)*(np.sqrt(rng.random(repeats))*5)[:,None]+offset[0]
  stamps=[]
  for dx,dy in source:
   im=images[rng.integers(len(images))]
   if broad:im=gaussian_filter(im,1.5)
   stamps.append(map_coordinates(im,[y[u]+35-dy,x[u]+35-dx],order=1))
  U=np.stack(stamps)
  draw=rng.integers(len(samples),size=N);ids=rng.integers(repeats,size=N)
  A=np.zeros((N,len(xy)));B=A.copy();C=A.copy();R=np.zeros(N);H=np.zeros_like(A,bool)
  groups={}
  for n,r in enumerate(draw):groups.setdefault(samples[r][-1],[]).append(n)
  for key,j in groups.items():
   w,ok,f,f0=masks[key]
   A[j]=[samples[i][2]for i in draw[j]]
   B[j]=U[ids[j]]@f.T
   R[j]=U[ids[j]]@w
   H[j]=ok
   C[j]=f0
  for frac in [0,.003,.01,.03,.10]:
   values=np.where(H,(A+B*frac)/(1+R[:,None]*frac)-C,-np.inf)
   success=values.max(1)>.005
   matched=np.linalg.norm(xy[values.argmax(1)]-source[ids],axis=1)<=2
   idx=0
   if limits[0]==5.5:
    sid,k,_,_=samples[draw[idx]]
    _,im,m=next(r for r in stars if r[0]==sid)
    im=np.rot90(im,k).copy();m=np.rot90(m,k)&tm
    amp=residual(im,m,q)[-1]
    im[u]+=frac*amp*U[ids[idx]]
    exact=residual(im,m,q)[0][loc]
    assert np.allclose(values[idx][H[idx]],exact[H[idx]])
   out.append(dict(annulus=limits[0]/10,broad=int(broad),contrast=frac,above=int(sum(success)),located=int(sum(success&matched)),N=N))
 return out
if __name__=='__main__':write('area.csv',run(613,(5.5,14.5))+run(642,(7,16)))
