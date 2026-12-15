from inject import *
from scipy.stats import spearmanr
def central(test):
 return np.nanmedian(test)
def diagnostics():
 out=[];within=[];fields=[];summ=[]
 days_diff=np.array([np.median(col('mid')[day==d])-T for d in days])
 near=(rank>0)&(abs(days_diff)<=45)
 train=rank>0
 assert near.sum()>=3
 for ap in apertures:
  v=flux(ap)
  for bi,b in enumerate(BAND):
   idx=(cam==cam0)&(band==b)
   ev=event&idx
   z,rr,r=estimate(v,idx,days,train)
   mask=(idx&~event)
   for name,cut,cc,dd in [('standard',np.inf,cand,train),('FWHM<4',4,cand,train),('FWHM<3',3,cand,train),('FWHM<2.5',2.5,cand,train),('similar color',np.inf,cand&(abs(bg-bg[0])<.30),train),('45 days',np.inf,cand,near),('45 days FWHM<3',3,cand,near),('before',np.inf,cand,train&(days_diff<0)),('after',np.inf,cand,train&(days_diff>0))]:
    a,w,h=estimate(v,idx&(fwhm<cut),days,dd,choice=cc)
    k=h[ev];q=k[np.isfinite(k)]
    omit=np.array([central(np.delete(q,i))for i in range(len(q))]) if len(q)>3 else np.full(1,np.nan)
    out.append(dict(aperture=ap,band=b,variant=name,nref=len(w),ntrain=np.isfinite(a[dd]).sum(),event=a[0],nframe=len(q),scatter=mad(a[dd]),omit_lo=np.min(omit),omit_hi=np.max(omit)))
   q=col('mid')[ev];signal=-np.log1p(-.011*eventshape(b,21)[:,100])
   def end_minus_start(x):
    x=x[np.isfinite(x)]
    n=len(x)//2
    if n<2:return np.nan
    return central(x[-n:])-central(x[:n])
   def differences(x):
    return np.array([end_minus_start(x[idx&(day==d)])for d in days])
   u=differences(r)
   for d,g in zip(days,u):within.append(dict(aperture=ap,band=b,date=d,late_minus_early=g,prediction_if_nominal=end_minus_start(signal)))
   nights=bin_median(v,idx,days)
   for j in np.flatnonzero(match):
    h,_,res=estimate(v,idx,days,train,j,night=nights)
    fields.append(dict(aperture=ap,band=b,source=sid[j],late_minus_early=end_minus_start(res[ev]),night=h[0]))
   U=[q['late_minus_early']for q in fields if q['band']==b and q['aperture']==ap]
   L=[q['night']for q in fields if q['band']==b and q['aperture']==ap]
   avg_air=np.array([central(air[idx&(day==d)])for d in days]);avg_see=np.array([central(fwhm[idx&(day==d)])for d in days])
   cor=lambda x:spearmanr(z[1:],x[1:],nan_policy='omit').statistic
   summ.append(dict(aperture=ap,band=b,evening=z[0],rank_tail=np.sum(np.array(L)>=z[0]),field_n=np.isfinite(L).sum(),expected=end_minus_start(signal),drift=u[0],field_med=central(U),field_mad=mad(U),night_med=central(u[1:]),night_mad=mad(u[1:]),rho_air=cor(avg_air),rho_seeing=cor(avg_see)))
 write('stress.csv',out);write('within.csv',within);write('field_slopes.csv',fields);write('summary.csv',summ)
if __name__=='__main__':diagnostics()
