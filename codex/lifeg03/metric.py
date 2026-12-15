from common import *
from gather import P,dp
from scipy.stats import trim_mean
from itertools import product
from concurrent.futures import ThreadPoolExecutor
data=list(csv.DictReader(open('meta.csv')))
z=np.load('ap.npz');A=z['A']
def col(k,t=float):return np.array([t(r[k])for r in data])
assert np.array_equal(z['id'],col('id',str)) and np.array_equal(z['sid'],sid)
event=col('event',int)>0;day=col('day',int)
cam=col('camera',str);band=col('band',str)
time=col('mid')-t0+P
clean=(A[:,:,0]<=1.5)&(A[:,:,1]==0)&(A[:,:,2]<.9)&(A[:,:,3]==0)
ref=(mag>10.5)&(mag<13.5)&(abs(bg-bg[0])<.85)
ref[0]=False
masks={'both':np.ones(len(day),bool),'early':time<0,'late':time>0}
grid=np.linspace(-dp-.004,dp+.004,151)
def template(index,dur=21):
 # phase grid ordered by increasing period at cycle -1
 t=time[index,None]+grid
 exp=col('exposure')[index,None]/86400
 a=np.mean([model(t+k*exp,dur)for k in np.linspace(-.5,.5,17)],axis=0)
 return -2.5*np.log10(1-.011*a)
def sane_med(y,axis=0):return np.nanmedian(y,axis=axis)
def data_for(mask,ap):
 q={'Kron':4,5:5,7:6,9:7}[ap]
 raw=A[mask,:,q]/col('exposure')[mask,None]
 return np.where(clean[mask]&(raw>0),-2.5*np.log10(raw),np.nan)
def byday(y,d,days):
 return np.stack([sane_med(y[d==j])for j in days])
def calibrated(y,d,ev,kind,subset='both',slot=None):
 train=~ev
 dates=np.unique(d[train])
 baseline=sane_med(byday(y,d,dates))
 dy=y-baseline
 sel=ref&(np.isfinite(y[train]).mean(0)>=.75)
 if kind in ('odd','even'):sel&=(sid.astype(np.int64)//128)%2==int(kind=='odd')
 val=np.full_like(dy,np.nan)
 for j in [0,*np.where(ref)[0]]:
  idx=sel.copy();idx[j]=False
  if idx.sum()<5:continue
  mean=dy[:,idx]
  corr=sane_med(mean,1)
  corr[np.isfinite(mean).sum(1)<5]=np.nan
  val[:,j]=dy[:,j]-corr
 visits=byday(val,d,dates)
 den=np.sum(np.isfinite(visits),axis=0)
 mu=sane_med(visits);mu[den<5]=np.nan
 corrected=val-mu
 event_depth=sane_med(corrected[ev])
 event_depth[~np.isfinite(corrected[ev]).all(axis=0)]=np.nan
 cal=np.array([v-sane_med(np.delete(visits,i,axis=0))for i,v in enumerate(visits)])
 return corrected,event_depth,cal,dates,sel
def calc(args):
 camera,b,ap,kind,period=args
 mask=(cam==camera)&(band==b)&(event|masks[period])
 y=data_for(mask,ap);d=day[mask];ev=event[mask]
 val,depth,cal,dates,sel=calibrated(y,d,ev,kind)
 i=np.flatnonzero(mask&event)
 M=template(i);exp0=np.median(M,axis=0)
 scope=np.isfinite(depth);base=cal[:,0];at=depth[0]
 q=dict(camera=camera,band=b,ap=ap,method=kind,period=period,nev=ev.sum(),good=np.isfinite(y[ev,0]).sum(),refs=sel.sum(),ndays=np.isfinite(base).sum(),dayrank=1+sum(base>=at),nfield=scope.sum(),fieldrank=sum(depth>=at),depth=at,predlow=exp0.min(),pred=exp0[75],predhigh=exp0.max(),date_mad=1.4826*sane_med(abs(base-sane_med(base))),field_mad=1.4826*sane_med(abs(depth[1:]-sane_med(depth[1:]))))
 rows=[]
 for j,f in enumerate(i):
  rows.append(dict(id=data[f]['id'],camera=camera,band=b,time=time[f],air=float(data[f]['air']),peak=A[f,0,2],delta=val[ev,0][j],minimum=M[j].min(),pred=M[j,75],maximum=M[j].max()))
 return q,rows,(depth,cal,dates,exp0)
def simulate(group,items,rng):
 n=8192
 depth=sane_med(np.stack([q[0]for q in items]))
 valid=np.isfinite(np.stack([q[0]for q in items])).all(axis=0)
 depth[~valid]=np.nan;obs=depth[0]
 valid[0]=False
 common=sorted(set.intersection(*(set(dates)for v,cal,dates,p in items)))
 cube=np.array([cal[np.searchsorted(dates,common)]for v,cal,dates,p in items])
 visit=np.median(cube,axis=0)
 target=visit[:,0];target=target[np.isfinite(target)]
 fields=depth[valid]
 training=visit[:,valid]
 training=training[np.isfinite(training)]
 q=dict(group=group,depth=obs,field_n=len(fields),field_ge=sum(fields>=obs),common=len(common),n_dates=len(target),date_ge=sum(target>=obs),ncal=len(training))
 if min(len(fields),len(target))<2 or len(training)<20:return q
 cut=np.quantile(training,.99)
 pred=np.median(np.stack([a[-1]for a in items]),axis=0)
 null=rng.choice(target,n)
 inp=rng.choice(pred,n)
 false=null>=cut;signal=null+inp
 flipped=rng.choice(fields,n)
 q.update(expected=pred[75],cut=cut,false=np.mean(false),power=np.mean(signal>=cut),lower=np.mean(signal<=obs),reverse=np.mean(null-inp>=cut),strong=np.mean(null+inp*4>=cut),field_false=np.mean(flipped>=cut),field_power=np.mean(flipped+inp>=cut),false_half=np.mean(null>pred[75]/2),power_half=np.mean(signal>pred[75]/2))
 return q
def main():
 args=list(product(['kb27','kb29'],['rp','B'],[7,'Kron',5,9],['all'],['both']))
 args+=list(product(['kb27','kb29'],['rp','B'],[7],['odd','even'],['both']))
 args+=list(product(['kb27','kb29'],['rp','B'],[7],['all'],['early','late']))
 with ThreadPoolExecutor(3)as pool:results=list(pool.map(calc,args))
 out=[];frames=[];collect={}
 for arg,(item,rows,parts) in zip(args,results):
  out.append(item)
  if arg[2:]==(7,'all','both'):
   frames+=rows;collect[arg[:2]]=parts
 write('sensitivity.csv',out);write('frames.csv',frames)
 rng=np.random.default_rng(333772)
 scores=[simulate(g,[v for k,v in collect.items()if g in k or g=='all'],rng)for g in ['all','kb27','kb29','B','rp']]
 for k,v in collect.items():scores.append(simulate('-'.join(k),[v],rng))
 keys=list(dict.fromkeys(a for q in scores for a in q))
 write('lco_score.csv',[{k:r.get(k,'')for k in keys}for r in scores])
if __name__=='__main__':main()
