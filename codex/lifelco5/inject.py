from survey import *
periods=np.linspace(1367.3,1368.3,201)
cam0='kb24';days=all_dates(cam0);rank=np.arange(len(days))
def eventshape(b,d):
 ii=np.where((cam==cam0)&(band==b)&event)[0]
 obs=[dict(mid=col('mid')[i],exposure=exp[i])for i in ii]
 return template(obs,periods,d)
def project(y,e):
 norm=(e**2).sum(axis=1)
 return (y*e).sum(axis=-1)/np.where(norm>1e-14,norm,np.nan)
def passes(y,e,cut):
 return (project(y,e)>cut)&np.all((e<=.0005)|(y>=e*.25),axis=-1)
def obtain(ap,mode,train):
 v=flux(ap,mode=='seeing')
 Y=np.empty((len(days),2));segments=[]
 for bi,b in enumerate(BAND):
  idx=(cam==cam0)&(band==b)
  z,_,r=estimate(v,idx,days,train,mode=mode)
  Y[:,bi]=z
  if mode=='night':r=v[:,0]
  segments.append([r[idx&(day==d)]for d in days])
 return Y,segments
def response(segments,shape,scale,indices):
 # rank map control visit exposures to June 2 cadence, keep nights and colors intact.
 out=np.zeros((len(indices),len(periods),2))
 for bi,b in enumerate(BAND):
  series=segments[bi];s=shape[bi]
  assert len(s)==len(series[0])
  for j,k in enumerate(indices):
   v=series[k]
   pick=np.rint(np.linspace(0,len(s)-1,len(v))).astype(int)
   y=-np.log1p(-scale[bi]*s[pick])
   out[j,:,bi]=np.nanmedian(v[:,None]+y,axis=0)-np.nanmedian(v)
 return out
def evaluate(ap,mode,fold,rng,photometry=obtain):
 train=(rank>0)&(rank%2==fold)
 Y,seq=photometry(ap,mode,train)
 good=np.isfinite(Y).all(axis=1)
 tr=np.where(good&train)[0]
 te=np.where(good&~train&(rank>0))[0]
 print(ap,mode,fold,'ntrain',len(tr),'ntest',len(te),'event',np.round(Y[0]*100,3))
 if min(len(tr),len(te))<4 or not good[0]:return [],[]
 null=Y[te,None,:]
 weight=np.bincount(rng.integers(0,len(te),size=8192),minlength=len(te))/8192
 rows=[];examples=[]
 for hours in [18,21,24,0]:
  shape=[eventshape(b,hours)for b in BAND]
  if hours==0:shape=[np.ones_like(v)for v in shape]
  e=np.stack([-np.log1p(-.011*s).mean(0)for s in shape],axis=1)
  cut=np.maximum(.5,np.quantile(project(Y[tr,None,:],e),.99,axis=0,method='higher'))
  below=project(Y[0],e)
  hit=passes(Y[0],e,cut)
  draws=dict(noise=null)
  for name,scale in [('signal',[.011,.011]),('half',[.0055,.0055]),('blue',[.011,0]),('bright',[-.011,-.011])]:
   draws[name]=null+response(seq,shape,scale,te)
  if hours==0:assert np.allclose(draws['signal']-null,-np.log1p(-.011),atol=1e-11)
  checks={name:passes(v,e,cut)for name,v in draws.items()}
  checks['as_shallow']=project(draws['signal'],e)<=below
  for i,p in enumerate(periods):
   if not np.isfinite(cut[i]):continue
   r=dict(aperture=ap,mode=mode,fold=fold,hours=hours,period=p,ntrain=len(tr),ntest=len(te),B=Y[0,0],I=Y[0,1],expected_B=e[i,0],expected_I=e[i,1],score=below[i],threshold=cut[i],target_hit=int(hit[i]))
   for name,q in checks.items():
    r[name]=np.mean(q[:,i]);r[name+'_draws']=weight@q[:,i]
   rows.append(r)
   if hours==0 or(hours==21 and i in [0,80,100]):examples.append(r)
   if hours==0:break
 return rows,examples
if __name__=='__main__':
 rng=np.random.default_rng(142857)
 records=[];samples=[]
 for ap,mode,fold in itertools.product(apertures,['frame','night','seeing'],range(2)):
  a,b=evaluate(ap,mode,fold,rng);records+=a;samples+=b
 if not records:raise SystemExit('insufficient paired control visits')
 write('sensitivity.csv',records);write('subset.csv',samples)
