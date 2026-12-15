from pack import *
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from functools import lru_cache
from scipy.ndimage import gaussian_filter1d
y,x=np.mgrid[-4:5,-4:5]
xy=np.stack([x.ravel(),y.ravel()],1)
B=np.column_stack([np.ones(len(xy)),xy])
P=np.eye(len(xy))-B@np.linalg.pinv(B)
assert np.max(abs(P@B))<1e-12
T=np.load('stamps.npz')
im=T['im'].astype(float)
src=list(csv.DictReader(open('sources.csv')))
z=list(csv.DictReader(open('images.csv')))
assert len(z)==70
pos=T['pos']-11;J=T['jac']
off=np.array([.429,.55]);axis=off/np.linalg.norm(off)
def write(path,rows):
 with open(path,'w')as f:
  w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
  w.writeheader()
  for r in rows:w.writerow({k:(f'{v:.8g}'if isinstance(v,(np.floating,float))else v)for k,v in r.items()})
loose=False
def valid_pair(a):
 finite=np.isfinite(a)
 return finite.mean((1,2)).min()>=.9 and finite[:,7:16,7:16].sum((1,2)).min()>=(60 if loose else 72) and finite[:,10:13,10:13].sum((1,2)).min()>=(8 if loose else 9)
def project(a,m):
 return np.einsum('nij,nj->ni',m,np.nan_to_num(a))
def projection(raw):
 out=[]
 for a in raw:
  m=np.isfinite(a)
  proj=np.zeros((81,81))
  proj[np.ix_(m,m)]=np.eye(sum(m))-B[m]@np.linalg.pinv(B[m])
  assert abs(proj@B).max()<1e-10
  out.append(proj)
 return np.stack(out)
@lru_cache(None)
def frames(i,epoch):
 ids=[]
 for j,r in enumerate(z):
  if int(r['epoch'])!=epoch or int(r['b'])!=1:continue
  if int(r['valid']) and int(z[j+1]['valid']) and valid_pair(im[j:j+2,i]):ids.append(j)
  assert r['visit']==z[j+1]['visit'] and int(z[j+1]['b'])==3
 return np.array(sorted(ids,key=lambda j:z[j]['mjd']),int)
def sigma(b):return (6.1 if b==1 else 6.5)/2.35482
@lru_cache(None)
def radii(i,e,b):
 js=frames(i,e)+(b==3)
 dist=(xy-pos[js,i,None,:])@np.linalg.inv(J[js,i]).transpose(0,2,1)
 signal=im[js,i,7:16,7:16].reshape(len(js),-1)@P
 return np.linalg.norm(dist,axis=-1),signal
@lru_cache(None)
def radial(b,i):
 # Empirical unprojected shape from bright unsaturated control cutouts after outer-sky subtraction
 edges=np.arange(0,17,.65);values=[]
 for k,r in enumerate(src[1:],1):
  if k==i or len(frames(k,0))<4 or float(r['snr'])<15:continue
  js=frames(k,0)+(b==3)
  d,_=radii(k,0,b)
  a=im[js,k,7:16,7:16].reshape(len(js),-1)
  f=a-np.nanmedian(a[d>9])
  scale=np.nanmean(f[d<2.5])
  if scale<=0:continue
  values.append(np.stack([d.ravel(),(f/scale).ravel()]))
 assert len(values)>=6
 ds,fs=np.hstack(values)
 v=np.array([np.nanmedian(fs[(ds>=lo)&(ds<hi)]) for lo,hi in zip(edges[:-1],edges[1:])])
 assert np.isfinite(v[:18]).all()
 v=gaussian_filter1d(np.nan_to_num(v),.8)
 x=(edges[:-1]+edges[1:])/2
 v[x>12]=0
 return CubicSpline(np.r_[-x[::-1],x],np.r_[v[::-1],v],extrapolate=False)
def model(X,b,i,kind):
 if kind=='gaussian':return np.exp(-.5*(X/sigma(b))**2)
 return radial(b,i)(np.minimum(X,15)).clip(0)
def dataset(i,e,b,half='all'):
 jj=frames(i,e)
 if half!='all':jj=np.array_split(jj,2)[int(half)]
 js=jj+(b==3)
 d=(xy-pos[js,i,None,:])@np.linalg.inv(J[js,i]).transpose(0,2,1)
 sky=im[js,i].copy()
 Y,X=np.mgrid[-11:12,-11:12]
 outer=sky[:,np.hypot(X,Y)>6]
 noise=np.nanmedian(abs(outer-np.nanmedian(outer,axis=1)[:,None]),axis=1)*1.4826
 assert np.min(noise)>0
 rate=10**(.4*np.array([float(z[j]['magzp'])for j in js]))
 rate/=np.median(rate)
 raw=sky[:,7:16,7:16].reshape(len(js),-1)
 matrices=projection(raw)
 vals=project(raw,matrices)/noise[:,None]
 return js,d,vals,rate/noise,noise,matrices
def fit(i,e,b,kind,half='all'):
 js,d,v,r,_,matrices=dataset(i,e,b,half)
 def shape(offset):
  t=project(model(np.linalg.norm(d-offset,axis=2),b,i,kind),matrices)*r[:,None]
  return t/np.linalg.norm(t)
 def residual(offset):
  q=shape(offset)
  return (v-q*(q*v).sum()).ravel()
 fit=least_squares(residual,[0.,0.],bounds=(-4.,4.),ftol=2e-10,xtol=2e-10)
 s0=np.sum(v*shape([0,0]));s1=np.sum(v*shape(off));sopt=np.sum(v*shape(fit.x))
 cov=np.linalg.pinv(fit.jac.T@fit.jac)
 return dict(i=i,epoch=e,b=b,half=half,profile=kind,n=len(js),east=fit.x[0],north=fit.x[1],projection=fit.x@axis,formal=np.sqrt(axis@cov@axis),edge=int(abs(fit.x).max()>3.99),s0=s0,s1=s1,sopt=sopt,delta=max(0,s1)**2-max(0,s0)**2)
def run():
 out=[];diff=[]
 for e in (0,1):
  for kind in ('gaussian','empirical'):
   for h in ['all','0','1']:
    vals={}
    for i in range(len(src)):
     if len(frames(i,e))<(2 if i==0 and e==1 else 4):continue
     a,c=[fit(i,e,b,kind,h)for b in [1,3]];out.extend([a,c])
     vals[i]=np.array([c[k]-a[k]for k in ['east','north']])
    for i,v in vals.items():
     off0=np.median([vv for k,vv in vals.items()if k!=i and k!=0],axis=0)
     d=v-off0
     diff.append(dict(i=i,epoch=e,profile=kind,half=h,raw_east=v[0],raw_north=v[1],east=d[0],north=d[1],projection=d@axis,ncontrol=len(vals)-1))
 pre='loose_' if loose else ''
 write(pre+'fits.csv',out);write(pre+'relative.csv',diff)
if __name__=='__main__':
 loose='--loose'in sys.argv
 run()
