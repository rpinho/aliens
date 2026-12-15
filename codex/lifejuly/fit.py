from input import *
from astropy.io import fits
from functools import lru_cache
from itertools import product
import concurrent.futures
@lru_cache()
def data():
 a=read(folder/'center.csv')+read(folder/'baseline.csv')
 assert len(a)==len(set((r['observer'],r['jd'],r['band']) for r in a))==400
 s=[r for r in a if r['observer'] in ['DUBF','HBB']and r['type']=='CCD'and r['err'] and float(r['err'])>0]
 p,t,ok=patrol()
 jd=np.array([float(r['jd'])for r in s])
 out=[(x,y,r['observer'],r['band'],float(r['mag']),float(r['err']))for x,y,r in zip(bjd(jd)-target,jd,s)]
 out+=[(x-target,x,'ASAS-'+r['camera'],r['band'],float(r['mag']),float(r['mag_err'])) for x,r,k in zip(t,p,ok)if k and abs(x-target)<=20]
 assert all(np.isfinite(m)and np.isfinite(e)and e>0 for x,y,u,b,m,e in out)
 return out
@lru_cache()
def signal():
 d=fits.getdata(folder/'tess15.fits')
 x=d['TIME']+2457000-T
 f=d['PDCSAP_FLUX'].astype(float);k=(d['QUALITY']==0)&(f>0)
 mid=np.median(f[k&(abs(x)>1.4375)&(abs(x)<3)])
 q=np.arange(-.48,.481,.002)
 curve=np.array([-2.5*np.log10(np.median(f[k&(abs(x-v)<.012)])/mid)for v in q])
 assert np.isfinite(curve).all()
 return q,np.maximum(curve,0)
def shape(x,d):
 if d=='TESS':return np.interp(x,*signal())*(abs(x)<.45)
 return -2.5*np.log10(1-.011*np.clip((d/48-abs(x))/.18,0,1))
def records(duration=21,midnight=False,radius=20,drop='',join=False):
 k=np.linspace(-.014,.014,29)
 obs=[];sc={};dates={}
 a=[(x,int(jd+.5*midnight),who,b,m,max(.003,e))for x,jd,who,b,m,e in data()if abs(x)<=radius and who!=drop and (join or not who.startswith('ASAS'))]
 for key in sorted(set(r[2:4]for r in a)):
  group=[r for r in a if r[2:4]==key]
  bl=[r for r in group if abs(r[0])>1.5]
  med={date:np.median([r[4]for r in bl if r[1]==date])for date in sorted(set(r[1]for r in bl))}
  if len(med)<3:continue
  dates[key]=med
  mu=np.median(list(med.values()))
  sig=1.4826*np.median(abs(np.array(list(med.values()))-mu))
  sc[key]=sig
  se=1.2533*max(.003,sig,np.median([r[5]for r in bl]))/np.sqrt(len(med))
  for x,j,w,b,m,e in group:
   y=shape(x-k,duration)
   if y.max()>0:obs.append(dict(key=key,date=(w,j),diff=m-mu,err=e,base=se,template=y,n=len(med)))
 for a in obs:a['sys']=max(.004,np.median([sig for (who,b),sig in sc.items() if who==a['key'][0]]))
 return obs,dates
def analyze(case):
 i,(name,args,mult)=case
 rows,dates=records(**args)
 b=dict(name=name,n=len(rows),sites=len(set(q['key'][0] for q in rows)))
 if not rows:return b
 b.update(min_dates=min(q['n'] for q in rows),max_dates=max(q['n'] for q in rows))
 C=np.diag([r['err']**2 for r in rows])
 for s,key,f in [('base','key',1),('sys','date',mult)]:
  for id in sorted(set(q[key]for q in rows)):
   x=np.array([r[s]*f if r[key]==id else 0 for r in rows]);C+=np.outer(x,x)
 M=np.stack([q['template']for q in rows]);M=M[:,M.max(0)>0]
 L=np.linalg.cholesky(C)
 W=np.linalg.solve(C,M);norm=np.sqrt((M*W).sum(0));W/=norm
 Q=np.linalg.solve(L,M)
 assert np.allclose(np.linalg.norm(Q,axis=0),norm)
 assert np.allclose(Q/norm,L.T@W)
 N=8192
 u,v=np.random.default_rng(13693+i),np.random.default_rng(58732+i)
 cut=np.quantile(np.max(u.normal(size=(N,len(C)))@L.T@W,1),.99)
 z=v.normal(size=(N,len(C)))@L.T@W
 null=z.max(1);inj=v.integers(0,len(norm),N)
 effects=M[:,inj].T@W
 full=(z+effects).max(1)
 assert (z+8*effects).max(1).mean()>null.mean()
 y=np.array([r['diff']for r in rows])
 s=y@W
 groups=sorted(set(q['date']for q in rows))
 signs=np.array([[combo[groups.index(r['date'])]for r in rows]for combo in product([-1,1],repeat=len(groups))])
 flips=((signs*y)@W).max(1)
 b.update(sysmin=min(r['sys']*mult for r in rows),sysmax=max(r['sys']*mult for r in rows),normmin=norm.min(),normmax=norm.max(),cut=cut,false_alarm=np.mean(null>=cut),power=np.mean(full>=cut),half=np.mean((z+.5*effects).max(1)>=cut),reversed=np.mean((z-effects).max(1)>=cut),strong=np.mean((z+8*effects).max(1)>=cut),score=s.max(),max_null_tail=(1+sum(null>=s.max()))/(N+1),full_lower=(1+sum(full<=s.max()))/(N+1),scale_mid=s[len(s)//2]/norm[len(s)//2],flip_tail=np.mean(flips>=s.max()-1e-10),flip_n=len(flips))
 return b
def control():
 a,d=records()
 assert len(a)==3 and all(r['key'][0]=='DUBF' for r in a)
 dates=sorted(set.intersection(*(set(d[r['key']])for r in a)))
 y=np.array([[d[r['key']][date]for r in a]for date in dates])
 z=np.median([r['diff'] for r in a])
 err=np.array([np.median(row-np.median(np.delete(y,j,axis=0),axis=0))for j,row in enumerate(y)])
 full=np.median([q['template'][14]for q in a])
 trial=np.random.default_rng(733).choice(err,8192)
 write('control.csv',[dict(dates=len(dates),full=full,false_at_half=np.mean(trial>=full/2),power_at_half=np.mean(trial+full>=full/2),as_deep=int(sum(err>=z)),as_shallow_injected=int(sum(err+full<=z)))])
if __name__=='__main__':
 data();signal()
 cases=[('primary',{},1),('double',{},2),('midnight',dict(midnight=True),1),('short',dict(radius=10),1),('dropD',dict(drop='DUBF'),1),('dropH',dict(drop='HBB'),1)]
 for d in [18,24,'TESS']:
  cases.append((str(d),dict(duration=d),1))
 for drop in ['','HBB','DUBF']:
  cases.append(('joint24'+drop,dict(duration=24,join=True,drop=drop),1))
 with concurrent.futures.ThreadPoolExecutor(3)as pool:out=list(pool.map(analyze,enumerate(cases)))
 control();write('power.csv',out)
