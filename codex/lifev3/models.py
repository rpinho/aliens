from acquire import *
from functools import lru_cache
from scipy.stats import trim_mean
from astropy.io import fits
p=next(r for r in read('opportunities.csv')if r['label']=='G03')
P=float(p['P']);dp=(float(p['hi'])-float(p['lo']))/2
spec={'W2':(T-1035.11,.014),'Gminus':(T-P,dp+.004),'Gplus':(T+P,dp+.004),'Gtwo':(T+2*P,2*dp+.004),'TESS':(T,.004)}
def key(r):
 return tuple(r[k]for k in ['field','camera','band','image_num'])
def phot(i):
 f=folder/(i+'.csv')
 return list(csv.DictReader(r for r in open(f)if not r.startswith('#')))
def valid(r):return r['quality']=='0'and r['detected']=='1'and float(r['mag_err'])>0
@lru_cache
def matches():
 a,t,ok=patrol()
 stars=['patrol'];ref=[{key(r):r for r in a if valid(r)}]
 assert np.sum(ok)==len(ref[0])
 for r in read('selected.csv'):
  i=r['id']
  f=folder/(i+'-summary.json')
  if not f.exists():continue
  q=json.loads(f.read_text())
  if q['crowding']['apertures'][0]['percent']>20:continue
  m=phot(i)
  assert str(q['gaia']['dr3']['source_id'])==i
  filt=[z for z in m if valid(z)and z['field']=='F2006+46_0982']
  lu={key(z):z for z in filt}
  assert len(lu)==len(filt)
  ref.append(lu);stars.append(i)
 return stars,ref
@lru_cache
def windows(cat,width):
 center,dt=spec[cat]
 stars,ref=matches()
 obs=ref[0]
 near=[k for k,r in obs.items() if abs(float(r['bjd'])-center)<.4375+dt]
 assert len(set(k[:3]for k in near))==1
 keys=sorted([k for k,r in obs.items()if abs(float(r['bjd'])-center)<width and k[:3]==near[0][:3]],key=lambda k:float(obs[k]['bjd']))
 for k in keys:
  assert max(abs(float(q[k]['bjd'])-float(obs[k]['bjd']))for q in ref if k in q)<.001
 x=np.array([float(obs[k]['bjd'])-center for k in keys])
 d=np.floor(x+center)
 m=np.array([[float(q[k]['mag'])if k in q else np.nan for k in keys]for q in ref])
 err=np.array([float(obs[k]['mag_err'])for k in keys])
 return x,d,m,err
def med(y,trim=False):
 z=y[np.isfinite(y)]
 return (trim_mean(z,.2)if trim else np.median(z)) if len(z)else np.nan
def series(cat,width,mode):
 x,d,m,err=windows(cat,width)
 c,t=spec[cat]
 event=abs(x)<.4375+t
 base=abs(x)>1.7
 days=np.unique(d[base])
 summary=dict(cat=cat,width=width,mode=mode,nref=len(m)-1,ndates=len(days),images=event.sum(),start_hr=x[event].min()*24,end_hr=x[event].max()*24)
 out=[]
 for exclude in [None]+list(days):
  train=base&(d!=exclude)
  trial=event if exclude is None else d==exclude
  bins=sorted(set(d[train]))
  avg=np.array([[med(y[d==j])for j in bins]for y in m])
  good=np.isfinite(avg).sum(1)>=3
  corr=m-np.array([med(y)for y in avg])[:,None]
  vals=[]
  for i,y in enumerate(corr):
   if not good[i]:vals.append(np.nan);continue
   idx=np.where(good)[0];idx=idx[(idx!=0)&(idx!=i)]
   if mode in ['odd','even']:idx=idx[idx%2==int(mode=='odd')]
   trim=mode=='trim'
   common=np.array([med(a,trim)if np.isfinite(a).sum()>=4 else np.nan for a in corr[idx].T]) if mode!='raw'else np.zeros(len(y))
   signal=y-common
   medians=np.array([med(signal[d==j],trim)for j in bins])
   valid_signal=np.isfinite(signal[trial])
   val=med(signal[trial],trim)-med(medians,trim) if np.isfinite(medians).sum()>=3 and valid_signal.all() else np.nan
   vals.append(val)
  out.append(vals)
 return summary,x[event],err[event],np.array(out)
@lru_cache
def tess():
 d=fits.getdata(folder/'tess15.fits');t=d['TIME']+2457000-T
 f=d['PDCSAP_FLUX'].astype(float);ok=(d['QUALITY']==0)&(f>0)
 y=np.median(f[ok&(abs(t)>1.4375)&(abs(t)<3)])
 a=np.arange(-.62,.621,.002)
 return a,np.maximum(0,np.array([-2.5*np.log10(np.median(f[ok&(abs(t-q)<.012)])/y)for q in a]))
def models(x,cat):
 t=x[:,None]-np.linspace(-1,1,101)*spec[cat][1]
 s=-2.5*np.log10(1-.011*np.clip((.4375-abs(t))/.18,0,1))
 v=np.interp(t,*tess())*(abs(t)<.45)
 return np.median(s,axis=0),np.median(v,axis=0)
if __name__=='__main__':
 print(len(matches()[0]))
 for name in spec:
  x,d,m,e=windows(name,20)
  print(name,m.shape,len(set(d[abs(x)>1.7])),np.isfinite(m).sum(0)[abs(x)<.4375+spec[name][1]])
