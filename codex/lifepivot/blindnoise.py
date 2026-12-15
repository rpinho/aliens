from fit import *
def check(b):
 obs=retrieve(b);a,c,J=obs[0]
 im=centered(a,c);controls=np.array([centered(q,p)for i,(q,p,v)in obs.items() if i])
 model=psf(controls);sec=extended(model)
 # Subtract radial empirical PSF only. Compare with aperture residual direction.
 radius=np.linalg.norm(xy@np.linalg.inv(J).T,axis=2);zone=radius<.7
 power=np.sum(im[zone]*model[zone])/np.sum(model[zone]**2)
 core=power*model
 rem=im-core
 region=(radius>.8)&(radius<1.7)
 peak=np.unravel_index(np.where(region,rem,-np.inf).argmax(),radius.shape)
 vector=np.linalg.solve(J,xy[peak])
 print(b,'peak of core-subtracted residual arcsec E,N and separation from prediction',vector.round(3),round(np.linalg.norm(vector-target),3))
 # Monte Carlo sign-flipped blank patches on the target, translated onto a point-source model
 mask=disk<=7
 rng=np.random.default_rng(2834)
 trial=[]
 for px,py in xy[(disk>=12)&(disk<=17)]:
  q=np.roll(im,(int(py),int(px)),axis=(0,1))[mask]
  trial.append(q-np.median(q))
 m=np.array(trial)
 print('blank patches',len(trial))
 for tag,s in [('PSF',model),('exp',sec)]:
  _,ratio,power,inv,current=fit(im,model,s,J)
  assert np.array_equal(current,mask)
  v=m[rng.integers(len(m),size=4096)]*rng.choice([-1.,1.],(4096,1))
  # Preserve complete patches with correlated pixel structure, use a primary-only source.
  estimates=(v+power*model[mask])@inv.T
  ok=estimates[:,0]>0
  estimate=estimates[ok,1]/estimates[ok,0]
  print(tag,'target ratio, blank ratio 16 50 84, hits, positive denom',round(ratio,4),np.percentile(estimate,[16,50,84]).round(4),sum(estimate>=ratio),sum(ok))
 # Forced angular control and a sky mask excluding the western neighbor
 v=np.load('stamps.npz');raw=v[b][0].astype(float)
 p=(xy-c)@np.linalg.inv(J).T
 dist=np.linalg.norm(p,axis=2)
 good=(dist>=4)&(dist<=6)&(np.linalg.norm(p-[-5.8,1.74],axis=2)>1.6)
 masked=raw-np.median(raw[good])
 ang=contrast(masked,c,J,.38)
 print('masked S/N, contrast, angle',round(np.max(masked[dist<.8])/(1.4826*np.median(abs(masked[good]))),2),round(ang[0],4),ang.argmax()*10)
if __name__=='__main__':
 for b in ['Z','Y','J','H','Ks']:check(b)
