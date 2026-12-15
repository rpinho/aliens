from common import *
data=np.load('ground.npz')
obs=data['obs'];ix=data['ix'];loc=pos[ix]*scale
sep=cKDTree(loc).query(loc,k=2)[0][:,1]
col=color[ix];g=mag[ix]
seed=((g>10.5)&(g<13.5)&(abs(col-color[0])<.85)&(sep>9))
seed[0]=False
dt=np.array([r['date']for r in seq]);cam=np.array([r['camera']for r in seq]);band=np.array([r['band']for r in seq]);win=np.array([r['visit']for r in seq])
def mad(z):return np.nanmedian(abs(z-np.nanmedian(z,axis=0)),axis=0)*1.4826
def stability(c,b):
 take=(dt!=event)&(cam==c)&(band==b)
 y=obs[take,:,:2].copy()
 y-=np.nanmedian(y,axis=0)
 y-=np.nanmedian(y[:,seed],axis=1)[:,None,:]
 return np.mean(mad(y),axis=1)
def correct(d,c,b,mode,part):
 cond=(dt==d)&(cam==c)&(band==b)
 v=[]
 for k in [0,1]:
  y=obs[cond&(win==k)]
  assert len(y)==4
  if part in ['odd','even']:y=y[(part=='even')*1::2]
  use=np.isfinite(y[:,:,:2]).all(axis=2)
  a=np.nanmedian(np.where(use[:,:,None],y,np.nan),axis=0)
  a[use.sum(0)<dict(primary=3,full=4,odd=2,even=2)[part]]=np.nan
  v.append(a)
 change=v[1][:,:2]-v[0][:,:2]
 refs=seed&np.isfinite(change).all(1)
 n=refs.sum()
 if n<6:return np.full_like(change,np.nan),n
 out=change.copy()
 X=np.column_stack((np.ones(len(change)),col-col[0],(v[0][:,2:]+v[1][:,2:])/2))
 if mode in ('color','field'):
  X=X[:,:2 if mode=='color' else 4]
  a=X[refs]
  coeff=np.linalg.lstsq(a,change[refs],rcond=None)[0]
  out=change-X@coeff
  # Linear regression's exact deleted residual including each comparison's leverage.
  H=np.diag(a@np.linalg.pinv(a))
  out[refs]/=(1-H[:,None])
 else:
  use=np.flatnonzero(refs)
  if mode=='stable':
   s=stability(c,b)
   use=use[np.argsort(s[use])]
  count=min(len(use),15)if mode=='stable' else len(use)
  out-=np.median(change[use[:count]],axis=0)
  for j in use[:count]:out[j]=change[j]-np.median(change[use[use!=j][:count]],axis=0)
 return out,n
def run():
 out={};rows=[]
 for c in cs:
  for d in sorted(set(dt[cam==c])):
   for mode,part in [('median','primary'),('median','full'),('median','odd'),('median','even'),('color','primary'),('field','primary'),('stable','primary')]:
    y=[]
    for b in bs:
     u,k=correct(d,c,b,mode,part)
     y.append(u)
     rows.append(dict(date=d,camera=c,filter=b,model=mode,cut=part,refs=k,count=np.isfinite(u[:,0]).sum(),change7=u[0,0],change10=u[0,1]))
    out[(c,d,mode,part)]=np.stack(y,axis=1)
 write('changes.csv',rows)
 return out
def events(out):
 rows=[];refs=[]
 for (c,d,m,p)in out:
  if d!=event or c!=cs[0]:continue
  a=np.concatenate([out[(c,d,m,p)]for c in cs],axis=1)
  w=np.array([float(r[k])for r in csv.DictReader(open('offsets.csv')) if (r['tic'],r['source'],r['shift'])==('185336364','PDC','0')for k in ('d55g','d55r','d81g','d81r')])
  good=np.isfinite(a).all((1,2))
  rms=np.sqrt(np.mean((a-w[None,:,None])**2,axis=(1,2)))
  hit=(a*w[None,:,None]>0).all((1,2))
  proj=(a*w[None,:,None]).sum((1,2))/(w@w*2)
  x=good.copy();x[0]=False
  for key,S in [('G16',sep),('G19',nearest[ix])]:
   for rad in [6,9,12]:
    for label,delta,dc in [('strict',1,.5),('broad',2,.85),('all',999,999)]:
     mask=x&(S>rad)
     if label!='all':mask&=(abs(g-g[0])<delta)&(abs(col-col[0])<dc)
     rows.append(dict(model=m,cut=p,neighbors=key,radius=rad,group=label,stars=mask.sum(),hits=hit[mask].sum(),target_hit=int(hit[0]),target_scale=proj[0],target_rms=rms[0],closer=sum(rms[mask]<=rms[0]),atleast=sum(proj[mask]>=proj[0])))
  if (m,p)==('median','primary'):
   for j in np.where(good&(sep>6))[0]:refs.append(dict(id=ids[ix[j]],G=g[j],bp_rp=col[j],sep16=sep[j],sep19=nearest[ix[j]],hit=int(hit[j]),rms=rms[j],scale=proj[j],**{f'd{v}_{r}':a[j,k,l] for k,v in enumerate(['55g','55r','81g','81r']) for l,r in enumerate([7,10])}))
  print(m,p,'target',hit[0],np.round(a[0].T.flatten()*100,3),'available',good.sum(),'near-G16',sum(good&(sep>9)),sum(hit&(sep>9)))
 write('selection.csv',rows);write('stars.csv',refs)
if __name__=='__main__':
 out=run()
 events(out)
