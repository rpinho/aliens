from trials import *
def abs_2016(f,a,m):
 days=np.unique(visit[old]);target=np.where(days==20161102)[0][0];base=days!=20161102
 v=np.full((len(days),3,len(sid)),np.nan)
 for i,d in enumerate(days):
  for j,b in enumerate(filters):
   k=(visit==d)&(band==b)
   q=f[k];avg=np.nanmedian(q,0);avg[np.isfinite(q).sum(axis=0)<3]=np.nan
   v[i,j]=avg
 z=np.empty_like(v)
 for i in range(len(days)):
  train=base.copy();train[i]=False
  z[i]=v[i]-np.nanmedian(v[train],axis=0)
  z[i][np.isfinite(v[train]).sum(axis=0)<5]=np.nan
 joint=z.mean(1)
 k=np.isfinite(joint[:,0])&base
 threshold=max(.0055,np.max(joint[k,0]))
 high=np.zeros((len(days),3));low=high.copy();null=high.copy()
 for j,b in enumerate(filters):
  ix=(visit==20161102)&(band==b)
  signal=center_predict(ix,'21')[:,24]
  for i,d in enumerate(days):
   x=f[(visit==d)&(band==b),0]
   s=signal[np.rint(np.linspace(0,len(signal)-1,len(x))).astype(int)]
   high[i,j]=np.nanmedian(x+s)-np.nanmedian(x)
   low[i,j]=np.nanmedian(x-s)-np.nanmedian(x)
   null[i,j]=np.nanmedian(x+.5*s)-np.nanmedian(x)
 row=dict(ap=a,method=m,gp=z[target,0,0],rp=z[target,1,0],ip=z[target,2,0],joint=joint[target,0],n=sum(k),days_deeper=np.sum(joint[k,0]>=joint[target,0]),mad=mad(joint[k,0]),threshold=threshold,expected=high[target].mean(),field_n=np.isfinite(joint[target,matched]).sum(),field_deeper=np.sum(joint[target,matched]>=joint[target,0]))
 for title,s in [('injection',high),('inverted',low),('half',null)]:
  q=joint[k,0]+s[k].mean(1)
  row[title]=np.mean(q>threshold);row[title+'_as_shallow']=np.mean(q<=joint[target,0])
 return row
def evaluate2():
 F=np.load('corrected.npz')
 tabs=[];dates=[];rng=np.random.default_rng(801)
 alt=[];shuffle=[]
 for key in F.files:
  f=F[key];a,m=key.split('_');isold=a in apps
  if isold:dates.append(abs_2016(f,a,m))
  keys=groups(f,isold)
  for group in (['2016']if isold else['2025','14']):
   masks=keys[group]
   for mode in ['21','PDC']:
    z=[center_predict(k,mode)for k in masks]
    refz=score(f,masks,z)[0][0,24]
    s=[];slope=[]
    for key1 in masks:
     z1=center_predict(key1,mode)[:,24]
     u=f[key1,0];x=mid[key1];H=np.stack([np.ones(len(x)),x-np.mean(x)],1)
     b=z1-np.mean(z1)
     u0=u-np.mean(u)
     x1=x-np.mean(x)
     slope.append((u0@b,b@b))
     # Random cyclic shifts preserving large-scale changes inside each visit
     idx=(np.arange(len(b))[None,:]+rng.integers(0,len(b),size=(8192,1)))%len(b)
     s.append(u0[idx]@b)
    agg=sum(s)/sum(q[1]for q in slope)
    direct=sum(q[0]for q in slope)/sum(q[1]for q in slope)
    assert abs(direct-refz)<1e-7
    shuffle.append(dict(label=group,ap=a,method=m,model=mode,scale=refz,n=8192,tail=np.sum(agg>=refz-1e-8),p99=np.quantile(agg,.99)))
   if group!='2025':continue
   for exclusion in [13,14,15,16]:
    used=[k for k in masks if not np.any(k&(visit==exclusion))]
    for cut in [None,1.7]:
     if cut:used=[k&(air<cut) for k in used if sum(k&(air<cut))>=12]
     if not used:continue
     for name in ['PDC','21']:
      z=[center_predict(k,name)for k in used];s,amp=score(f,used,z)
      alt.append(dict(ap=a,method=m,omit=exclusion,maxair=cut or 99,model=name,n=sum(sum(k) for k in used),scale=s[0,24],ncontrol=np.isfinite(s[matched,24]).sum(),fieldmad=mad(s[matched,24]),norm=amp[24]))
  if isold:continue
  for v in [0,1,2,3,4,5,6,7,8,9,11,12,13,14,15,16]:
   k=(visit==v)&np.isfinite(f[:,0])
   if k.sum()<12:continue
   n=k.sum()//3;delta=np.nanmedian(f[k][-n:],0)-np.nanmedian(f[k][:n],0)
   q=np.isfinite(delta)&matched
   tabs.append(dict(ap=a,method=m,visit=v,cam=camera[k][0],n=sum(k),delta=delta[0],field=sum(q),mad=mad(delta[q]),tail=np.sum(delta[q]>=delta[0]),median=np.nanmedian(delta[q])))
 write('mauivisits.csv',dates);write('omits.csv',alt);write('controls.csv',tabs);write('shuffles.csv',shuffle)
if __name__=='__main__':evaluate2()
