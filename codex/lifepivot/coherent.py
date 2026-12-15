from fit import *
def run():
 v=np.load('stamps.npz')
 z=retrieve('Z')
 shifted=[];allpts=[];rng=np.random.default_rng(413)
 for b in ['Z','Y','J','H','Ks']:
  obs=retrieve(b)
  keys=sorted(set(z)&set(obs)-{0})
  def expected(i):
   pos=np.linalg.solve(z[i][2],z[i][1]-v['Zp'][i])
   return v[b+'p'][i]+v[b+'J'][i]@pos
  residual=np.array([obs[i][1]-expected(i)for i in keys])
  offset=np.median(residual,0)
  field={i:contrast(a,expected(i)+offset,J,.38)for i,(a,c,J)in obs.items() if i in z}
  valid=sorted(set(field)-{0})
  vals=np.array([field[i] for i in valid])
  scale=1.4826*np.median(abs(vals))
  shifted.append({i:field[i]/scale for i in field})
  a,c,J=obs[0];c=expected(0)+offset;im=centered(a,c)
  pstar=psf([centered(w,u)for i,(w,u,J)in obs.items()if i])
  mask=disk<=3
  power=np.sum(im[mask]*pstar[mask])/np.sum(pstar[mask]**2)
  pos=xy@np.linalg.inv(J).T
  ring=(disk>=12)&(disk<=16)
  trial=[]
  for r in xy[ring]:
   vsky=np.linalg.solve(J,r)
   # Reject any cutout overlapping cataloged neighbors or host core.
   if min(np.linalg.norm(vsky-q) for q in [target,[-.86,-2.97],[-5.8,1.74],[0,0]])<3.2:continue
   patch=np.roll(im,(-r[1],-r[0]),axis=(0,1))
   patch-=np.median(patch[disk<7])
   trial.append(contrast(patch+power*pstar,np.zeros(2),J,.38))
  assert len(trial)>=20
  trial=np.array(trial)
  indices=rng.integers(len(trial),size=4096)
  vals=trial[indices]
  print(b,'patch count, relative contrast, same-angle hits, any-angle hits',len(trial),round(field[0][0],5),sum(vals[:,0]>=field[0][0]),sum(vals.max(1)>=field[0][0]))
  allpts.append(vals/scale)
 keys=set.intersection(*(set(f)for f in shifted))
 curves=np.array([np.mean([f[i] for f in shifted],0)for i in sorted(keys)])
 central=curves[0,0]
 q=np.array([f[0]for f in shifted])
 print('joint score and control maxima',round(central,3),round(curves[1:].max(),3),len(keys)-1)
 print('angle of strongest excess relative to prediction',curves[0].argmax()*10)
 for n in [1,5]:
  idx=rng.integers(0,36,(4096,n))
  y=q[np.arange(5)[None,:],idx].mean(1)
  print('rotations independent sets, at least as strong',n,sum(y>=central-1e-10))
 print('stack of independently drawn patches equal or higher at specified angle, any angle',sum(np.mean(allpts,0)[:,0]>=central),sum(np.mean(allpts,0).max(1)>=central))
if __name__=='__main__':run()
