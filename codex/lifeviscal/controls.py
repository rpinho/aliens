from transfer import *
def test():
 templates=np.load('templates.npy');vx,vy=np.load('separation.npy');offs=np.rint([np.zeros(2),vy,vx,vx+vy]).astype(int)
 signs=np.array([-1,1,1,-1])
 rng=np.random.default_rng(346756)
 y,x=np.mgrid[-40:41,-40:41];d=x*x+y*y
 sky=(d>26**2)&(d<=36**2);aper=d<=20**2
 def evaluate(cube,ref):
  skyval=np.median(cube[:,sky],axis=1)
  apflux=(cube[:,aper].sum(axis=1)-skyval*aper.sum())*1000/np.sum(ref[aper])
  t=ref[aper];t=t-t.mean()
  matched=(cube[:,aper]@t)*(1000/(t@t))
  return np.stack([apflux,matched],axis=1)
 img=np.zeros((512,1024));noise=np.zeros_like(img)
 for i,r in enumerate(manifest('manifest')):
  hd=load(r);h=hd[0].header
  assert h['ESO SEQ NODPOS']=='ABBA'[i%4]
  diff=hd[3].data.astype(float)*[1,-1,-1,1][i%4]/28
  img+=diff;noise+=diff*(-1)**(i//4)
 # only consider positions where all four beams and their backgrounds clear the excluded central column range
 pos=np.array([[xx,yy]for xx in range(633,805)for yy in range(43,290)])
 pos=pos[rng.choice(len(pos),3000,replace=False)]
 assert np.min(pos[:,0])-40>590 and np.max(pos[:,0])+offs[:,0].max()+40<1024 and np.max(pos[:,1])+offs[:,1].max()+40<512
 out=[]
 for batch in np.array_split(pos,50):
  def beams(st):
   return np.array([st[(batch[:,1]+dy)[:,None,None]+y,(batch[:,0]+dx)[:,None,None]+x]for dx,dy in offs])
  c=beams(img)
  aligned=np.mean(c*signs[:,None,None,None],axis=0)
  flipped=np.mean(c*np.array([1,1,-1,-1])[:,None,None,None],axis=0)
  scrambled=np.mean(beams(noise)*signs[:,None,None,None],axis=0)
  # Calibrate estimator against alternate star, including a fixed position error
  for refidx,ref in enumerate(templates):
   null=evaluate(aligned,ref)
   for k,data in enumerate([aligned,flipped,scrambled]):
    v=evaluate(data,ref)
    for j in range(2):out.extend((refidx,j,k,0,0,t,t) for t in v[:,j])
   for dx in [0,3]:
    p=np.roll(templates[1-refidx],dx,axis=1)
    for flux in [-20,-5,-1,1,5,20]:
     z=evaluate(aligned+p*(flux/1000),ref)
     for j in range(2):out.extend((refidx,j,3,dx,flux,u,(u-v)/flux) for u,v in zip(z[:,j],null[:,j]))
 out=np.array(out)
 rows=[]
 for g in np.unique(out[:,:5],axis=0):
  z=out[(out[:,:5]==g).all(axis=1),5:]
  np.testing.assert_equal(len(z),3000)
  v=z[:,0];r=z[:,1]
  rows.append(dict(ref=int(g[0]),method=['aperture','matched'][int(g[1])],kind=['blank','flipped','time_null','injection'][int(g[2])],dx=int(g[3]),flux=int(g[4]),n=len(v),mean=v.mean(),sd=v.std(ddof=1),low=np.quantile(v,.05),median=np.median(v),high=np.quantile(v,.95),median_response=np.median(r),sign_correct=np.mean(v*g[4]>0)if g[4]else -1))
 write('controls',rows)
if __name__=='__main__':test()
