from pack import *
from scipy.stats import binned_statistic
T0=2458730.164
def transit(dt,ingress=.18):
 return np.clip((.4375-abs(dt))/ingress,0,1)
def estimate(t,down='pdc',mode='linear'):
 q=np.load('tess15.npz')
 z=q['t']-T0;y=q[down].astype(float)
 good=np.isfinite(y)&(q['quality']==0)
 use=good&(abs(z)>.6)&(abs(z)<1.6)
 if mode=='linear':
  p=np.polyfit(z[use],y[use],1)
  y=y/np.polyval(p,z)
 else:y=y/np.median(y[use])
 return np.array([np.median(1-y[good&(abs(z-a)<.012)])if np.any(good&(abs(z-a)<.012)) else np.nan for a in t])
def schedule():
 rr=json.load(open('lco.json'))
 date=lambda r:r['DATE_OBS'][:10]
 t=Time([r['DATE_OBS'].replace('Z','')for r in rr],scale='utc')
 hours=(t.jd-2461332.2)*24
 primary=[(r,d)for r,d in zip(rr,hours)if -10.5<d<5.1*24+10.5]
 nights=set((date(r),r['INSTRUME'])for r,d in primary)
 print('Possible intersection',sorted(nights))
 assert len(nights)==1
 for filt in ['gp','B','ip']:
  days=set(date(r)for r in rr if r['INSTRUME']=='sq46' and r['FILTER']==filt and date(r)!='2026-10-20')
  print(filt,'usable baseline nights',len(days))
 # Upper bound on possible overlap with one 21 hr event. Mid-times rounded to UTC. 
 dates=np.array([t for r,t in primary])
 print('maximum center fraction',(21+np.ptp(dates)+.06)/(5.1*24))
 assert (21+np.ptp(dates)+.06)/(5.1*24)<.18
if __name__=='__main__':
 schedule()
 for source in ('pdc','sap'):
  for mode in ('linear','flat'):
   pred=estimate(np.arange(-.5,.501,.01),source,mode)
   print(source,mode,'max',np.nanmax(pred),'center',pred[50],'symmetric?',np.nanstd(pred-pred[::-1]))
