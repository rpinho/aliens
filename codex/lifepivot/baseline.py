from fit import *
def run():
 obsZ=retrieve('Z')
 v=np.load('stamps.npz')
 scores=[];scores0=[];scores1=[];scores2=[];controls=[]
 rng=np.random.default_rng(163)
 # Same physical sky centers across filters; partial overlaps and repeated stars are deliberate.
 y,x=np.mgrid[-5.4:5.41:.30,-5.4:5.41:.30]
 r=np.stack([x,y],-1)
 ok=(np.linalg.norm(r,axis=2)>=4)&(np.linalg.norm(r,axis=2)<=5.4)
 for q in [target,[-.86,-2.97],[-5.8,1.74],[0,0]]:
  ok&=np.linalg.norm(r-q,axis=2)>=3.2
 sky=r[ok]
 for b in ['Z','Y','J','H','Ks']:
  obs=retrieve(b);keys=sorted(set(obsZ)&set(obs)-{0})
  def expected(i):
   return v[b+'p'][i]+v[b+'J'][i]@np.linalg.solve(obsZ[i][2],obsZ[i][1]-v['Zp'][i])
  offset=np.median([obs[i][1]-expected(i)for i in keys],axis=0)
  a,c,J=obs[0];c=expected(0)+offset
  image=centered(a,c)
  pstar=psf([centered(obs[i][0],obs[i][1])for i in keys])
  mask=disk<=3
  power=np.sum(image[mask]*pstar[mask])/np.sum(pstar[mask]**2)
  pos=xy[16:-16,16:-16]@np.linalg.inv(J).T
  w=np.exp(-.5*np.sum((pos[None]-angles[:,None,None,:])**2,axis=-1)/.38**2)
  W=(w-np.roll(w,18,axis=0)).reshape(36,-1)
  centers=(sky@J.T)[:,None,None,:]
  loc=centers+xy[16:-16,16:-16]+24
  assert loc.min()>=0 and loc.max()<=48
  patches=map_coordinates(image,loc[:,:,:,::-1].transpose(3,0,1,2),order=1)
  raw=(patches+power*pstar[None,16:-16,16:-16]).reshape(len(patches),-1)@W.T
  norm=1.4826*np.median(abs(raw[:,0]-np.median(raw[:,0])))
  t=W@image[16:-16,16:-16].ravel()
  scores.append(raw/norm);scores0.append(t/norm)
  controls.append((norm,raw,t))
  print(b,'same-sky grid, target score, rotated max ≥',len(sky),round(t[0]/norm,3),sum(raw.max(1)>=t[0]))
 a=np.mean(scores,0);b=np.mean(scores0,0)
 print('all bands, target and largest patch, rank≥',round(b[0],3),round(a.max(),3),sum(a.max(1)>=b[0]))
 for j in range(5):
  a=np.delete(scores,j,0).mean(0);b=np.delete(scores0,j,0).mean(0)
  print('drop',j,round(b[0],3),round(a.max(),3),sum(a.max(1)>=b[0]))
if __name__=='__main__':run()
