from inject import *
def prediction(ap,mode,train,hold=0):
 v=flux(ap)
 xy=(pos-pos[0])*scale/600
 X=np.stack([np.ones_like(bg),bg-bg[0],mag-mag[0],*xy.T],axis=1)
 if mode=='color':X=X[:,:2]
 bv=np.zeros((len(days),2));seq=[]
 group=(mag>10.5)&(mag<14.5)&(bg>0)&(bg<2)
 group[0]=False;group[hold]=False
 for i,b in enumerate(BAND):
  idx=(cam==cam0)&(band==b)
  nights=bin_median(v,idx,days)
  center=np.nanmedian(nights[train],axis=0)
  eligible=group&(np.isfinite(nights[train]).mean(axis=0)>=.7)
  delta=np.full(len(day),np.nan)
  for k in np.flatnonzero(idx&np.isfinite(v[:,hold])):
   usable=eligible&np.isfinite(v[k])
   if usable.sum()<20:continue
   x=X[usable];y=(v[k]-center)[usable];w=np.ones(len(y))
   for _ in range(5):
    beta=np.linalg.lstsq(x*w[:,None],y*w,rcond=None)[0]
    r=y-x@beta
    w=np.sqrt(np.minimum(1,1.5*max(.002,mad(r))/np.maximum(abs(r),1e-12)))
   delta[k]=v[k,hold]-X[hold]@beta
  z=bin_median(delta,idx,days)
  if np.isfinite(z[train]).sum()<3:z[:]=np.nan
  bv[:,i]=z-np.nanmedian(z[train])
  seq.append([delta[idx&(day==d)]for d in days])
 return bv,seq
def run(model):
 ap,mode=model
 train=rank>0
 h=prediction(ap,mode,train)[0]
 for k in np.flatnonzero(train):
  h[k]=prediction(ap,mode,train&(rank!=k))[0][k]
 f=[]
 for j in np.where(match)[0]:
  u=prediction(ap,mode,train,j)[0][0]
  if np.isfinite(u).all():f.append(dict(aperture=ap,mode=mode,id=sid[j],B=u[0],I=u[1],mean=np.mean(u)))
 m=np.mean(h,axis=1)
 r=dict(aperture=ap,mode=mode,B=h[0,0],I=h[0,1],mean=m[0],mad_B=mad(h[1:,0]),mad_I=mad(h[1:,1]),mad_mean=mad(m[1:]),nvis=np.isfinite(m[1:]).sum(),deeper_vis=sum(m[1:]>=m[0]),nfield=len(f),deeper_field=sum(q['mean']>=m[0]for q in f))
 rng=np.random.default_rng(58923)
 s=[]
 for k in (0,1):
  _,a=evaluate(ap,mode,k,rng,prediction)
  s+=a
 return r,f,s
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(3)as pool:
  v=list(pool.map(run,itertools.product(apertures,['color','surface'])))
 write('surface.csv',[r[0]for r in v]);write('surface_fields.csv',sum((r[1]for r in v),[]))
 s=sum((r[2]for r in v),[])
 if s:write('surface_inject.csv',s)
