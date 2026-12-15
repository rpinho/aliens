from fitlib import *
from astropy.io import fits
F=fits.open('tess15.fits')
assert F[0].header['TICID']==185336364
d=F[1].data
t=d['TIME']+F[1].header['BJDREFI']-T
ok=(d['QUALITY']==0)
q=[r for r in read('merged.csv') if r['observer']=='CIVA' and r['band'] in ('Johnson V','Cousins R') and float(r['err'])>0]
x=bjd([float(r['jd'])for r in q])
m=np.array([float(r['mag']) for r in q])
e=np.array([float(r['err']) for r in q])
b=np.array([r['band'][-1] for r in q])
j=x.astype(int);k=int(T)
assert set(j[abs(x-T)<.4375])=={k}
assert len(set(r['date'][:10]for r in q if int(float(r['jd']))==k))==2
for f in 'RV':
 train=(abs(x-T)>1.4375)&(b==f)
 ids=sorted(set(j[train]))
 med=np.array([np.median(m[(j==i)&train])for i in ids])
 sel=(j==k)&(b==f)&(abs(x-T)<.4375)
 vals=np.median(m[sel])
 def diff(i):return round(1000*(vals-np.median(med[i])),3)
 leave=[diff(np.arange(len(med))!=i) for i in range(len(med))]
 print(f,len(ids),'baseline and omit range, before, after mmag',diff(slice(None)),min(leave),max(leave),diff(np.array(ids)<k),diff(np.array(ids)>k))
def center(y,x,band,slope):
 X=np.column_stack([band==a for a in 'RV']+([(band==a)*x for a in 'RV']if slope else []))
 return y-X@np.linalg.lstsq(X,y,rcond=None)[0]
def series(name,x):
 if name=='trapezoid':return -2.5*np.log10(1-.011*np.clip((.4375-abs(x))/.18,0,1))
 f=d[name].astype(float)
 base=np.nanmedian(f[ok&(abs(t)>1.4375)&(abs(t)<3)])
 assert all(np.sum(ok&(abs(t-w)<.012))>=6 for w in x)
 return -2.5*np.log10([np.nanmedian(f[ok&(abs(t-w)<.012)])/base for w in x])
rng=np.random.default_rng(1578)
for name in ['PDCSAP_FLUX','SAP_FLUX','trapezoid']:
 for slope in (False,True):
  scores={}
  for night in sorted(set(j)):
   ix=j==night
   if night!=k and min(abs(x[ix]-T))<=1.4375:continue
   if any((ix&(b==a)).sum()<10 or np.ptp(x[ix&(b==a)])<3/24 for a in 'RV'):continue
   u=x[ix]-night+k-T
   z=series(name,u)
   y=center(m[ix],u,b[ix],slope)
   a=center(z,u,b[ix],slope)
   w=a/(a@a)
   scores[int(night)]=float(w@y)
   X=np.column_stack([b[ix]==i for i in 'RV']+([(b[ix]==i)*u for i in 'RV']if slope else [])+[z])
   assert abs(np.linalg.lstsq(X,m[ix],rcond=None)[0][-1]-w@y)<1e-7
   if night!=k:continue
   # projected residuals absorb independent band constants and optional trends
   assert abs(w@z-1)<1e-8
   for drift in [0.,.01]:
    E=rng.normal(size=(8192,len(a)))*e[ix]
    E+=drift*rng.normal(size=(8192,1))*(u-u.mean())/np.ptp(u)
    E+=drift*.5*rng.normal(size=(8192,1))*np.cos(np.pi*2*(u-u.mean())/np.ptp(u))
    v=E@w
    crit=np.quantile(v[:4096],.99)
    print(name,'slope',slope,'drift',drift,'sham, planted, reversed per 4096',*[int(sum(v[4096:]+i>crit))for i in [0,1,-1]],'at least observed',int(sum(v[4096:]>=scores[k])))
  print('scales', {i:round(y,3)for i,y in scores.items()},'off nights >= observed',sum(y>=scores[k]for i,y in scores.items()if i!=k))
