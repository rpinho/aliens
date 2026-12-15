"""Differential centroids and opposite-aperture asymmetry in original coadds."""
import csv
import numpy as np
def table(fn):
 with open(fn+'.csv') as f:return list(csv.DictReader(f))
def save(fn,r):
 with open(fn+'.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=list(r[0]),lineterminator='\n');w.writeheader();w.writerows(r)
def centroids(im,iv,xy,width):
 # Return east, north offsets in arcsec. Fixed scale Gaussian mean shift.
 east,north=xy
 bg=np.nanmedian(np.where((east**2+north**2>3.4**2)&(iv>0),im,np.nan),axis=(1,2),keepdims=True)
 data=np.where((iv>0),im-bg,0)
 a=b=0.
 for n in range(16):
  weight=np.exp(-.5*((east-a)**2+(north-b)**2)/width**2)
  val=weight*data
  tot=np.sum(val,axis=(1,2),keepdims=True)
  a=np.sum(val*east,axis=(1,2),keepdims=True)/np.maximum(tot,1.e-5)
  b=np.sum(val*north,axis=(1,2),keepdims=True)/np.maximum(tot,1.e-5)
  a=np.clip(a,-1.,1.);b=np.clip(b,-1.,1.)
 return np.c_[a.ravel(),b.ravel()]
def compact(im,iv,xy):
 east,north=xy
 s=east**2+north**2
 bg=np.nanmedian(np.where((s>3.4**2)&(iv>0),im,np.nan),axis=(1,2),keepdims=True)
 # Ratio of two unnormalized Gaussian weighted fluxes
 data=np.where(iv>0,im-bg,0)
 flux=lambda r:(np.exp(-.5*s/r**2)*data).sum(axis=(1,2))
 return flux(.5)/flux(1.4)
def asym(im,iv,xy,cen,dx,dy):
 # Positive if more flux on side of the nominated object.
 east,north=xy
 x=east-cen[:,0,None,None];y=north-cen[:,1,None,None]
 bg=np.nanmedian(np.where((east**2+north**2>3.4**2)&(iv>0),im,np.nan),axis=(1,2),keepdims=True)
 data=np.where(iv>0,im-bg,0)
 flux=lambda dx,dy:(np.exp(-.5*((x-dx)**2+(y-dy)**2)/.38**2)*data).sum(axis=(1,2))
 return (flux(dx,dy)-flux(-dx,-dy))/flux(0,0)
def run():
 stats=[];offsets=[];contrast=[];morph=[]
 for dr in [10,9]:
  D=np.load(f'stamps{dr}.npz')
  for line in ['8012.0','8378.4','7847.2']:
   sample=[q for q in table('sample'+str(dr)) if q['line']==line]
   src=[q for q in table('sources'+str(dr)) if q['line']==line]
   dy,dx=np.indices((31,31))-15
   xy=np.array([-.262*(dx-np.array([float(q['x']) for q in sample])[:,None,None]),.262*(dy-np.array([float(q['y']) for q in sample])[:,None,None])])
   cube=lambda k:[D[line+b+k] for b in 'grz']
   iv=cube('invvar')
   for kind in ['image','model']:
    im=cube(kind)
    if kind=='image':
     ratio=np.array([compact(f,v,xy) for f,v in zip(im,iv)])
     for k,y in zip('grzX',list(ratio)+[np.median(ratio,axis=0)]):
      morph.append(dict(dr=dr,line=line,band=k,ratio=y[0],reference=np.median(y[1:]),n_lower=sum(y[1:]<=y[0])))
    for scale in [.55,.85,1.4]:
     cen=np.stack([centroids(f,v,xy,scale) for f,v in zip(im,iv)])
     delta=cen[-1]-cen[0];diff=delta-np.median(delta[1:],axis=0)
     dn=np.linalg.norm(diff,axis=1)
     stats.append(dict(dr=dr,line=line,scale=scale,data=kind,east=delta[0,0],north=delta[0,1],east_adj=diff[0,0],north_adj=diff[0,1],distance=dn[0],n_ctrl=len(dn)-1,ctrl_median=np.median(dn[1:]),ctrl95=np.quantile(dn[1:],.95),n_ge=sum(dn[1:]>=dn[0])))
     for i,a in enumerate(sample):
      offsets.append(dict(dr=dr,line=line,scale=scale,data=kind,obj=a['object'],row=i,**dict(zip(['E_g','N_g','E_r','N_r','E_z','N_z'],cen[:,i,:].ravel()))))
     if scale!=.55 or line=='7847.2':continue
     for obj in src[1:3]:
      x,y=float(obj['east']),float(obj['north'])
      dist=np.hypot(x,y)
      if dist>3:continue
      vv=np.array([asym(f,v,xy,c,x,y) for f,v,c in zip(im,iv,cen)])
      controls=[]
      for angle in np.arange(16)*np.pi/8:
       controls.append(np.mean([asym(f,v,xy,c,dist*np.cos(angle),dist*np.sin(angle)) for f,v,c in zip(im,iv,cen)],axis=0))
      maxctrl=np.array(controls)[:,1:].max(axis=0);val=vv.mean(axis=0)
      contrast.append(dict(dr=dr,line=line,kind=kind,obj=obj['obj'],g=vv[0,0],r=vv[1,0],z=vv[2,0],avg=val[0],ctrlmed=np.median(val[1:]),ctrlmad=np.median(abs(val[1:]-np.median(val[1:]))),ctrl_max=np.max(maxctrl),n_max_ge=sum(maxctrl>=val[0])))
 save('centroids',stats);save('offsets',offsets);save('contrast',contrast);save('morphology',morph)
if __name__=='__main__':run()
