from pairs import *
# Cartesian projection of sky onto tangent plane centered on propagated target
def tangent(p):
 a,d=np.deg2rad(p).T
 ac,dc=np.deg2rad(pos[0])
 u=np.cos(d)*np.cos(a-ac)
 denom=np.sin(d)*np.sin(dc)+u*np.cos(dc)
 return np.stack([np.cos(d)*np.sin(a-ac),np.sin(d)*np.cos(dc)-u*np.sin(dc)],axis=-1)/denom[:,None]*206264.806247
xy=tangent(pos[ix])
v=tangent(pos[ids=='2081900944807842560'])[0]
z=np.load('positions.npz')['z']
def plate(raw,quadratic):
 good=np.isfinite(raw).all(1)&(sep>9)&np.isfinite(col)&(g<14.5)&(g>10.5)
 good[0]=False
 x,y=((raw-[1500,1000])/1000).T
 X=np.column_stack((np.ones(len(raw)),x,y,col-col[0]))
 if quadratic:X=np.column_stack((X,x*x,y*y,x*y))
 # Two clipping steps, then adjust own-star leverage using analytical leave-one-out.
 for k in range(3):
  idx=np.flatnonzero(good)
  assert len(idx)>30
  coef=np.linalg.lstsq(X[idx],xy[idx],rcond=None)[0]
  delta=X@coef-xy
  if k==2:
   H=np.diag(X[idx]@np.linalg.pinv(X[idx]))
   delta[idx]/=(1-H[:,None]);break
  good&=np.linalg.norm(delta,axis=-1)<.15
 return delta
def run():
 w=np.array([float(r[k])for r in csv.DictReader(open('offsets.csv'))if (r['tic'],r['source'],r['shift'])==('185336364','PDC','0')for k in ('d55g','d55r','d81g','d81r')])
 rows=[]
 for j,k in enumerate(['windowed','7','10']):
  for quadratic in (0,1):
   delta=np.array([plate(raw,quadratic)for raw in z[:,:,j]])
   visits=[]
   for c,b in itertools.product(cs,bs):
    dat=delta[((cam==c)&(band==b))[dt==event]].reshape(2,4,len(ix),2)
    mn=np.nanmedian(dat,axis=1)
    mn[np.sum(np.isfinite(dat[:,:,:,0]),axis=1)<3]=np.nan
    visits.append(mn[1]-mn[0])
   D=np.stack(visits).transpose(1,0,2)
   # d = -v w if the whole measured depth change comes from the secondary.
   best=-(D*w[None,:,None]).sum(axis=1)/(w@w)
   proj=(best@v)/(v@v)
   good=np.isfinite(proj)&(sep>9)
   assert good[0]
   for name,mask in [('strict',(abs(g-g[0])<1)&(abs(col-col[0])<.5)),('broad',(abs(g-g[0])<2)&(abs(col-col[0])<.85))]:
    m=mask&good;m[0]=False
    b=proj[m]
    rng=np.random.default_rng(8352)
    sample=rng.choice(b,8192)
    th=np.quantile(sample[:4096],.99,method='higher')
    rows.append(dict(method=k,quadratic=quadratic,controls=name,stars=len(b),east=best[0,0],north=best[0,1],proj=proj[0],med=np.median(b),low=np.quantile(b,.025),high=np.quantile(b,.975),false=np.mean(sample[4096:]>th),power=np.mean(sample[4096:]+1>th),**{f'proj_mas{i}':float(D[0,i]@v/np.linalg.norm(v)*1000)for i in range(4)}))
 write('astrometry.csv',rows);print('neighbor east/north',v,'expected mas',-np.linalg.norm(v)*w*1000)
if __name__=='__main__':run()
