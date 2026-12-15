from direction import *
from scipy.ndimage import map_coordinates,spline_filter
from scipy.signal import fftconvolve
from functools import lru_cache
disk=np.linalg.norm(xy,axis=-1)
def retrieve(b):
 v=np.load('stamps.npz')
 good={i:(im,c,J) for i,im,c,s,J in data(b)}
 if 0 not in good:
  z={i:(im,c,J)for i,im,c,s,J in data('Z')}
  common=sorted(set(z)&set(good))
  def origin(i):
   delta=np.linalg.solve(z[i][2],z[i][1]-v['Zp'][i])
   return v[b+'p'][i]+v[b+'J'][i]@delta
  residual=np.array([good[i][1]-origin(i)for i in common])
  cen=origin(0)+np.median(residual,axis=0)
  im=v[b][0].astype(float)
  bg=im[(disk>12)&(disk<17)]
  good[0]=(im-np.median(bg),cen,v[b+'J'][0])
 return good
def centered(a,c):
 return shift(a,-c[::-1],order=3,mode='constant')
def psf(raw):
 imgs=np.array(raw)
 flux=imgs[:,disk<5].sum(1)
 assert np.all(flux>0)
 stack=np.median(imgs/flux[:,None,None],axis=0)
 for _ in range(2):
  flux=imgs[:,disk<5]@stack[disk<5]/np.sum(stack[disk<5]**2)
  stack=np.median(imgs/flux[:,None,None],axis=0)
 stack*=np.clip(9-disk,0,1)
 return stack/stack.sum()
def extended(a):
 k=np.exp(-disk*.34136*1.678/.50);k/=k.sum()
 return fftconvolve(a,k,mode='same')
shifts=np.array([[u,v] for u in np.arange(-1,1.01,.3333333333)for v in np.arange(-1,1.01,.3333333333)if u*u+v*v<=1.00001])
shifts[np.abs(shifts)<1e-6]=0
j0=np.flatnonzero((shifts==0).all(1))[0]
def profile(a,pos,mask):
 loc=(xy[mask][None,:,:]-pos[:,None,:]+24)[:,:,::-1].transpose(2,0,1)
 return map_coordinates(a,loc,order=3,mode='constant')
def fit(a,star,secondary,J,direction=target,nuis=False):
 mask=disk<=(11 if nuis else 7)
 parts=[profile(star,shifts,mask),profile(secondary,shifts+J@direction,mask),np.ones((len(shifts),mask.sum()))]
 if nuis:parts.append(profile(star,shifts+J@[-.86,-2.97],mask))
 A=np.stack(parts,axis=-1);inv=np.linalg.pinv(A)
 b=a[mask]
 m=inv@b
 j=np.argmin(((np.einsum('ijk,ik->ij',A,m)-b)**2).sum(1))
 assert m[j,0]>0 and m[j0,0]>0
 return m[j,1]/m[j,0],m[j0,1]/m[j0,0],m[j0,0],inv[j0],mask
def solve(b):
 obs=retrieve(b);imgs={i:centered(a,c)for i,(a,c,J)in obs.items()}
 ctrl=sorted(set(obs)-{0})
 ratios=[];inject=[];null=[]
 for i in [0]+ctrl:
  star=psf([imgs[u]for u in ctrl if u!=i])
  J=obs[i][-1];a=imgs[i]
  pairs=[]
  for kind,model in enumerate([star,extended(star)]):
   free,fixed,power,inv,mask=fit(a,star,model,J)
   pairs.extend([free,fixed])
   if i==0:
    nuisance=fit(a,star,model,J,nuis=True)
    print(b,'PSF'if not kind else 'exp','wider nuisance free fixed',np.round(nuisance[:2],4))
   else:
    # Rotate both injected and recovered apertures, solving fixed-coordinate least squares in batches
    profile0=star[mask];rotated=profile(model,angles@J.T,mask)
    A=np.stack([np.broadcast_to(profile0,rotated.shape),rotated,np.ones_like(rotated)],2)
    inv=np.linalg.pinv(A)
    m=inv@a[mask]
    inject.append((kind,m[:,0],m[:,1],power,rotated,inv))
   if kind==1 and not i:
    # Same primary weight projected into nominally blank patches
    av=[]
    for pos in np.arange(0,360,15):
     u,v=np.rint(15*np.array([np.cos(np.deg2rad(pos)),np.sin(np.deg2rad(pos))])).astype(int)
     if abs(v+J[1]@target)>17 or abs(u+J[0]@target)>17:continue
     blank=np.roll(a,(-v,-u),axis=(0,1))
     av.append((inv@blank[mask])[1]/power)
    print(b,'blank aperture percentiles',np.percentile(av,[16,50,84]).round(4))
  ratios.append(pairs)
 r=np.array(ratios);scale=1.4826*np.median(abs(r[1:]-np.median(r[1:],0)),0)
 print(b,'N',len(ctrl),'target PSF free/fixed and exp free/fixed',r[0].round(4),'control median',np.median(r[1:],0).round(4),'control scale',scale.round(4))
 print(b,'at least as high',(r[1:]>=r[0]).sum(0))
 return r,inject
def controls(inj):
 rng=np.random.default_rng(180)
 for kind in [0,1]:
  rows=[r for r in inj if r[0]==kind]
  base=np.concatenate([np.stack([r[1],r[2]],1)for r in rows])
  amp=np.repeat([r[3] for r in rows],36)
  vectors=np.concatenate([r[4]for r in rows])
  inv=np.concatenate([r[5]for r in rows])
  q=rng.integers(0,len(base),4096)
  strength=rng.uniform(.1,.5,4096)
  planted=vectors[q]*(amp[q]*strength)[:,None]
  added=np.einsum('ijk,ik->ij',inv[q,:,:][:,:2,:],planted)
  actual=base[q]+added;est=actual[:,1]/actual[:,0]
  wrong=(q//36)*36+(q+18)%36
  null=base[wrong]+np.einsum('ijk,ik->ij',inv[wrong,:2],planted)
  print('rotated',kind,'median bias, p90 abs err, blank and opposite false >=0.2',round(np.median(est-strength),4),round(np.percentile(abs(est-strength),90),4),sum(base[q,1]/base[q,0]>=.2),sum(null[:,1]/null[:,0]>=.2))
  assert abs(added[:,0]).max()<1e-6
if __name__=='__main__':
 for b in bands:
  r,inj=solve(b)
  if b in ['Z','Y','J','H','Ks']:controls(inj)
