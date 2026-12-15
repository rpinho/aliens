from metric import *
from scipy.stats import spearmanr
def slots(ok,slots,n):
 candidates=np.flatnonzero(ok&(day==n))
 if len(candidates)<2:return
 results=[]
 for i in slots:
  frac=(time[candidates]-time[i])*1.00273790935
  dt=np.abs(frac-np.rint(frac))*1440
  if min(dt)>50:return
  results.append(candidates[np.argmin(dt)])
 if len(set(results))<2:return
 return results
def detrend(m,kind):
 correction=np.full_like(m,np.nan)
 base=ref&np.isfinite(m)
 for j in np.where(ref|(np.arange(len(ref))==0))[0]:
  if not np.isfinite(m[j]):continue
  k=base.copy();k[j]=False
  if sum(k)<5:continue
  if kind=='color':
   X=np.column_stack([np.ones(len(m)),mag-mag[0],bg-bg[0]])
   y=m[k];x=X[k];w=np.ones(len(y))
   for _ in range(5):
    beta=np.linalg.lstsq(x*w[:,None],y*w,rcond=None)[0]
    res=y-x@beta;med=np.median(abs(res))
    w=np.sqrt(np.minimum(1,max(.002,med*2)/np.maximum(abs(res),1e-8)))
   expected=X[j]@beta
  else:expected=np.median(m[k])
  correction[j]=m[j]-expected
 return correction
def measure(a):
 ap,kind=a
 Y=data_for(np.ones(len(cam),bool),ap)
 ds=sorted(set(day));n0=int(day[event][0]);out=[];dr=[];courts={}
 for c,b in product(['kb27','kb29'],['B','rp']):
  mask=(cam==c)&(band==b)
  idx=np.flatnonzero(mask&event);midx=idx[np.argsort(abs(time[idx]))[:2]]
  mark={}
  for n in ds:
   j=slots(mask,midx,n)
   if not j:continue
   raw=Y[j[0]]-Y[j[1]]
   delta=detrend(raw,kind)
   mark[n]=delta
   if n==n0:
    k=ref&np.isfinite(raw)
    dr.append(dict(ap=ap,method=kind,site=c,band=b,n=sum(k),raw=raw[0],med=np.median(raw[k]),target=delta[0],rank=sum(delta>=delta[0]),r_mag=spearmanr(mag[k],raw[k]).statistic,r_color=spearmanr(bg[k],raw[k]).statistic,first_peak=A[j[0],0,2],second_peak=A[j[1],0,2],delta_air=col('air')[j[0]]-col('air')[j[1]],peak75_ok=int(max(A[j,0,2])<.75)))
  courts[c,b]=mark
 for group in ['kb27','kb29','both']:
  q=[v for k,v in courts.items()if k[0]==group or group=='both']
  dates=sorted(set.intersection(*(set(v)for v in q))-{n0})
  stars=np.mean([k[n0] for k in q],axis=0)
  diffs=np.array([np.mean([k[d][0]for k in q])for d in dates])
  valid=np.isfinite(diffs);ok=np.isfinite(stars)
  agree=np.all(np.stack([k[n0]for k in q])>0,axis=0)
  out.append(dict(ap=ap,method=kind,group=group,depth=stars[0],field_n=ok[1:].sum(),field_ge=sum(stars[1:]>=stars[0]),same_sign=sum(agree[1:]),control_n=sum(valid),control_ge=sum(diffs>=stars[0]),control_mean=np.nanmean(diffs),control_sd=np.nanstd(diffs)))
 return out,dr
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:rows=list(pool.map(measure,product([7,5,9,'Kron'],['median','color'])))
 write('shape.csv',sum([r[0]for r in rows],[]))
 write('field.csv',sum([r[1]for r in rows],[]))
