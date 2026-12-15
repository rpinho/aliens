from inject import *
from scipy.stats import spearmanr
# A dedicated detector of magnitude-dependent biases in the ensemble.
def fit(v,train):
 summaries=[];agg=[];nrows=[]
 for b in BAND:
  idx=(cam==cam0)&(band==b)
  visits=bin_median(v,idx,days)
  center=np.nanmedian(visits[train],axis=0)
  group=match&(np.isfinite(visits[train]).sum(axis=0)>=.7*train.sum())
  for k,d in enumerate(days):
   use=group&np.isfinite(visits[k])
   if use.sum()<8:continue
   a=idx&(day==d)
   sky=np.nanmedian(D[a,0,6]);brightness=np.nanmedian(D[a,0,1])
   y=visits[k]-center
   x=center-center[0]
   X=np.stack([np.ones_like(bg),x,bg-bg[0]],axis=1)
   coef=np.linalg.lstsq(X[use],y[use],rcond=None)[0]
   # Interpolate to target brightness using just nearby comparison stars.
   dist=(x/.45)**2+((bg-bg[0])/.45)**2
   closest=np.argsort(np.where(use,dist,np.inf))[:5]
   global_med=np.nanmedian(y[use])
   summaries.append(dict(band=b,date=d,sky=sky,sky_ratio=sky/brightness,flux=brightness,moonfrac=np.median(col('moonfrac')[a]),moonalt=np.median(col('moonalt')[a]),n=sum(use),rho_G=spearmanr(y[use],mag[use]).statistic,rho_flux=spearmanr(y[use],center[use]).statistic,slope=coef[1],raw=y[0]-global_med,fit=y[0]-coef[0],nearest=y[0]-np.nanmedian(y[closest]),median_dist=np.median(abs(x[closest]))))
   if k==0:
    for j in np.flatnonzero(use):
     nrows.append(dict(band=b,id=sid[j],mag=mag[j],brightness=x[j],color=bg[j],delta=y[j]-global_med,closest=int(j in closest)))
  q=[r for r in summaries if r['band']==b]
  xx=lambda key:np.array([r[key]for r in q])
  for key in ['raw','fit','nearest']:
   r=xx(key)
   agg.append(dict(band=b,method=key,event=r[0]-np.nanmedian(r[1:]),scatter=mad(r[1:]),deeper=np.sum(r[1:]>=r[0]),n=np.isfinite(r[1:]).sum(),sky_rho=spearmanr(xx('sky_ratio')[1:],xx('slope')[1:],nan_policy='omit').statistic))
 return summaries,agg,nrows
if __name__=='__main__':
 for key,file in enumerate(['bias.csv','bias_summary.csv','nearest.csv']):
  rows=[]
  for ap in apertures:
   for q in fit(flux(ap),rank>0)[key]:rows.append(dict(aperture=ap,**q))
  write(file,rows)
