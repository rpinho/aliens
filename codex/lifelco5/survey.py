from common import *
from collections import defaultdict
from schedule import template
import itertools
meta=list(csv.DictReader(open('meta.csv')))
data=np.load('phot.npz')
assert np.array_equal(sid,data['sid'])
D=data['value']
col=lambda name,typ=float:np.array([typ(r[name])for r in meta])
day=np.array([r['date'][:10]for r in meta]);cam=col('camera',str);band=col('band',str)
event=np.isin(day,['2023-06-01','2023-06-02'])
air=col('air');fwhm=col('seeing');exp=col('exposure')
flag=(D[:,:,3]==0)&(D[:,:,2]<.9*col('saturation')[:,None])&(D[:,:,7]<1.5)&(col('wcs')[:,None]==0)
cand=(mag>10.5)&(mag<13.5)&(abs(bg-bg[0])<.85)
cand[0]=False
match=(abs(mag-mag[0])<1.5)&(abs(bg-bg[0])<.75);match[0]=False
apertures={'fixed':0,'kron':1,'image':8}
def mad(x,axis=0):return np.nanmedian(abs(x-np.nanmedian(x,axis=axis,keepdims=True)),axis=axis)*1.4826
def flux(ap,good=False):
 ok=flag&((fwhm<4 if good else np.ones(len(day),bool))[:,None])
 f=np.where(ok,D[:,:,apertures[ap]]/exp[:,None],np.nan)
 return np.where(f>0,-np.log(f),np.nan)
def describe():
 rows=[]
 for c,b in itertools.product(CAM,BAND):
  for d in sorted(set(day[(cam==c)&(band==b)])):
   valid=(cam==c)&(band==b)&(day==d)
   T=D[valid,0]
   row=dict(camera=c,band=b,date=d,N=sum(valid),WCSfail=sum(col('wcs')[valid]!=0),maxsep=np.nanmax(T[:,7]),seeing=np.nanmedian(fwhm[valid]),air=np.nanmedian(air[valid]),peakfraction=np.nanmax(T[:,2]/col('saturation')[valid]),rate_min=np.nanmin(T[:,1]/exp[valid]),rate_max=np.nanmax(T[:,1]/exp[valid]),formal_error=np.nanmedian(T[:,5]/T[:,1]),poisson_floor=1/np.sqrt(np.nansum(T[:,1])))
   for name in apertures:
    u=flux(name)[valid]
    row[name]=np.isfinite(u[:,0]).sum()
    row[name+'_refs']=np.sum(cand&(np.sum(np.isfinite(u),axis=0)>=3))
   rows.append(row)
 write('quality.csv',rows)
def bin_median(v,idx,days):
 result=[]
 for d in days:
  z=v[idx&(day==d)]
  a=np.nanmedian(z,axis=0)
  result.append(np.where(np.sum(np.isfinite(z),axis=0)>=3,a,np.nan))
 return np.array(result)
def select(nights,train,j,choice):
 elig=choice&(np.isfinite(nights[train]).mean(axis=0)>=.70)
 elig[j]=False
 # previous target is always excluded, and each held-out comparison independently.
 assert not elig[0]and not elig[j]
 if elig.sum()<5:return np.array([],int)
 base=nights[train];r=base-np.nanmedian(base,axis=0)
 rough=np.nanmedian(r[:,elig],axis=1)
 noise=mad(r-rough[:,None])
 rr=np.argsort(np.where(elig,noise,np.inf))
 rr=rr[elig[rr]][:15]
 return rr
def estimate(v,idx,days,train,j=0,mode='frame',choice=cand,night=None):
 if night is None:night=bin_median(v,idx,days)
 rr=select(night,train,j,choice)
 if len(rr)<5:return np.full(len(days),np.nan),rr,np.full(len(day),np.nan)
 zero=np.nanmedian(night[train][:,rr],axis=0)
 def net(z):
  x=z[:,rr]-zero
  o=z[:,j]-np.nanmedian(x,axis=1)
  o[np.sum(np.isfinite(x),axis=1)<5]=np.nan
  return o
 delta=net(v)
 z=net(night)if mode=='night'else bin_median(delta,idx,days)
 base=train&np.isfinite(z)
 if sum(base)<3:return np.full(len(days),np.nan),rr,np.full(len(day),np.nan)
 if mode=='trend':
  if sum(base)<8:return np.full(len(days),np.nan),rr,np.full(len(day),np.nan)
  X=np.array([[1,np.nanmedian(air[idx&(day==d)]),np.nanmedian(fwhm[idx&(day==d)])]for d in days])
  base&=np.isfinite(X).all(1)
  if sum(base)<8 or np.linalg.matrix_rank(X[base])<3:return np.full(len(days),np.nan),rr,np.full(len(day),np.nan)
  model=X@np.linalg.lstsq(X[base],z[base],rcond=None)[0]
 else:model=np.full(len(days),np.nanmedian(z[base]))
 result=z-model
 return result,rr,np.where(idx,delta-model[0],np.nan)
def all_dates(c):
 return np.array(sorted(set(day[(cam==c)&event]))+sorted(set(day[(cam==c)&~event])))
def compare(c='kb24'):
 days=all_dates(c)
 assert len(days)>=4
 rows=[];fields=[];sets=[];out={}
 for ap,mode in itertools.product(apertures,['frame','night','trend','seeing']):
  v=flux(ap,mode=='seeing')
  both=np.zeros((len(days),2))
  for bi,b in enumerate(BAND):
   idx=(cam==c)&(band==b)
   train=np.arange(len(days))>0
   z,rr,_=estimate(v,idx,days,train,mode=mode)
   refs=sid[rr]
   for ref in refs:sets.append(dict(aperture=ap,mode=mode,band=b,source=ref))
   for j in range(1,len(days)):
    leave=train.copy();leave[j]=False
    z[j]=estimate(v,idx,days,leave,mode=mode)[0][j]
   both[:,bi]=z
  for d,(B,I)in zip(days,both):rows.append(dict(aperture=ap,mode=mode,date=d,B=B,I=I,average=(B+I)/2,color=B-I))
  if mode in ['frame','night']:
   held=np.full((len(sid),2),np.nan)
   for bi,b in enumerate(BAND):
    idx=(cam==c)&(band==b)
    nights=bin_median(v,idx,days)
    for j in range(1,len(mag)):
     held[j,bi]=estimate(v,idx,days,train,j,mode,night=nights)[0][0]
   for j in np.where(np.isfinite(held).all(axis=1))[0]:
    fields.append(dict(aperture=ap,mode=mode,id=sid[j],matched=int(match[j]),G=mag[j],color=bg[j],B=held[j,0],I=held[j,1],average=held[j].mean()))
   print(ap,mode,'target',np.round(both[0]*100,3),'night scatter',np.round(mad(both[1:])*100,3),'joint controls',np.isfinite(held).all(axis=1).sum(),'matched',np.isfinite(held[match]).all(axis=1).sum(),'field scatter',np.round(mad(held[match])*100,3))
  out[ap+'_'+mode]=both
 write('visits.csv',rows);write('held.csv',fields);write('refs.csv',sets)
 np.savez_compressed('loo.npz',**out)
if __name__=='__main__':describe();compare()
