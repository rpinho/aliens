import numpy as np,csv
from collections import defaultdict
from astropy.io import fits
from astropy.wcs import WCS
from astropy import log
log.setLevel('ERROR')
def read(p):return list(csv.DictReader(open(p+'.csv')))
def save(p,rows):
 if not rows:return
 with open(p+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:'%.10g'%v if isinstance(v,(float,np.floating))else v for k,v in r.items()})
def arr(rows,k):return np.array([float(r[k]) for r in rows])
target=read('target_reference')[0];ID=target['source_id'];v=np.array([float(target[k])for k in ['pmra','pmdec']])/1000
speed=np.linalg.norm(v);u=v/speed;rot=np.column_stack([u,[-u[1],u[0]]])
R0=.4696
allW=sorted(set(r['source']for r in read('w/months_field2')))
allD=set(r['source']for r in read('d/control_summary'))
common=sorted(set(allW)&allD)
assert len(common)==65 and ID not in common
rng=np.random.default_rng(590030)
angles=dict(zip(allW,rng.uniform(-np.pi,np.pi,len(allW))))
def positions(label,keys):
 h=np.array([angles[k]if k!=ID else 0. for k in keys])
 a,z=np.ones(len(h)),np.zeros(len(h))
 X,Y={'fixed':(z,z),'plus':(a,z),'minus':(-a,z),'up':(z,a),'down':(z,-a),'random':(np.cos(h),np.sin(h)),'gain90':(z,z),'gain110':(z,z),'null':(z,z)}[label]
 return np.column_stack([R0+.5*X,.5*Y])
geom=['fixed','plus','minus','up','down','random','gain90','gain110']
wv=arr(read('w/mixed'),'f');t=(arr(read('w/mixed'),'mjd')-57388.5)/365.25
ss=np.r_[0,0,arr(read('w/neowise'),'vid')%2]
def wise(key,x):
 e=np.array([int(r['visit'])for r in x])
 V=np.array([[float(r[c])for c in ('ga_u','ga_v','mo_u','mo_v')]for r in x]).reshape(-1,2,2)*.001
 A=np.column_stack([np.ones(len(e)),ss[e]])
 f=wv[e];q=f-A@np.linalg.lstsq(A,f,rcond=None)[0]
 m=-speed*t[e]*f
 z=np.column_stack([A,f,m])
 score=np.linalg.lstsq(z,V.reshape(-1,4),rcond=None)[0][-1].reshape(2,2)
 weights=q/(q@q)
 return score,np.einsum('n,nij->ij',weights,V),-weights@m
def wisetable():
 data=defaultdict(list)
 for r in read('w/months_field2')+read('w/months_object2'):data[r['source']].append(r)
 return {k:wise(k,v)for k,v in data.items()}
def fractions(w):
 s=fits.getdata('ckp00_4500.fits',1);a=s['WAVELENGTH'].astype(float)
 y=s['g45']*a*a;phot=y/np.interp(1.e4*5000/4500,a,y)*26.8
 def thermal(T):
  norm=5000/T
  return (norm/w)**3*np.expm1(14387.768775/(T*norm))/np.expm1(14387.768775/(T*w))
 hot=thermal(1000)
 return (15.53718-5.64159)*hot/(np.interp(w*1.e4,a,phot)+9.13803*thermal(230)+15.53718*hot)
Y,X=np.mgrid[-4:5,-4:5]
ring=np.hypot(X,Y)>=3.5
x=X[2:7,2:7].ravel().astype(float)
y=Y[2:7,2:7].ravel().astype(float)
def quality(stamps,flags,var):
    good=np.isfinite(stamps)&np.isfinite(var)&(var>0)&((flags&~((1<<21)|(1<<12)))==0)
    bg=np.where(good[:,ring],stamps[:,ring],np.nan)
    present=np.isfinite(bg).any(axis=1)
    bg[~present,:]=0
    sky=np.nanmedian(bg,axis=1)
    mad=1.4826*np.nanmedian(abs(bg-sky[:,None]),axis=1)
    noise=np.maximum(mad,np.sqrt(np.nanmedian(np.where(present[:,None,None],np.where(good,var,np.nan),1),axis=(1,2))))
    peak=np.max(stamps[:,3:6,3:6],axis=(1,2))-sky
    ok=present&good[:,3:6,3:6].all(axis=(1,2))&(good[:,2:7,2:7].sum((1,2))>=20)&(peak>=8*noise)&(noise>0)
    return ok,good[:,2:7,2:7].reshape(len(ok),25),peak/noise,sky
def template(psfs,k,u,v):
    # Spatially nearest effective PSF, bilinearly interpolated in subpixel phase.
    # Return intensity per unit amplitude and derivatives in fitted x and y.
    xx=16+5*(x-u[:,None]);yy=16+5*(y-v[:,None])
    ix=np.clip(np.floor(xx).astype(int),0,31);iy=np.clip(np.floor(yy).astype(int),0,31)
    a=xx-ix;b=yy-iy
    z=k[:,None]
    A=psfs[z,iy,ix];B=psfs[z,iy,ix+1]
    C=psfs[z,iy+1,ix];D=psfs[z,iy+1,ix+1]
    mask=((xx>=0)&(xx<=32)&(yy>=0)&(yy<=32))*25.
    f=mask*((1-a)*(1-b)*A+a*(1-b)*B+(1-a)*b*C+a*b*D)
    fx=-5*mask*((1-b)*(B-A)+b*(D-C))
    fy=-5*mask*((1-a)*(C-A)+a*(D-B))
    return f,fx,fy
def fit(z,mask,psfs,k,width,mode):
    z=np.where(mask,z,0)
    # Independent initial guess from the brightest inner 3x3 pixel.
    center=np.where((abs(x)<=1)&(abs(y)<=1),z,-np.inf).argmax(1)
    u=x[center].copy();v=y[center].copy()
    amp=np.maximum(z.sum(1),z.max(1));sky=np.zeros(len(u))
    for _ in range(12):
        if mode=='epsf':f,dx,dy=template(psfs,k,u,v)
        else:
            q=x-u[:,None];r=y-v[:,None];w2=width[:,None]**2
            f=np.exp(-.5*(q*q+r*r)/w2)/(2*np.pi*w2)
            dx=f*q/w2;dy=f*r/w2
        # Use scaled derivative columns to keep the normal equations well-conditioned.
        design=np.stack([f,dx,dy,np.ones_like(f)],axis=2)*mask[:,:,None]
        jt=design.swapaxes(1,2)
        a,b,c,d=np.linalg.solve(jt@design+np.eye(4)*1e-10,jt@z[...,None])[...,0].T
        denom=np.maximum(a,.3*amp)
        denom=np.maximum(denom,1e-12)
        u=np.clip(u+np.clip(b/denom,-.4,.4),-1.6,1.6)
        v=np.clip(v+np.clip(c/denom,-.4,.4),-1.6,1.6)
    a[(np.hypot(u,v)>1.5)|(a<=0)]=np.nan
    return np.column_stack((u,v,a))
