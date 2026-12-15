from pairs import *
def null():
 out=run()
 e=next(r for r in csv.DictReader(open('offsets.csv'))if (r['tic'],r['source'],r['shift'])==('185336364','PDC','0'))
 W=np.array([float(e[k])for k in ('d55g','d55r','d81g','d81r')])
 rows=[];nights=[];allcurves=[]
 for mode in ('median','color','field','stable'):
  dates=[[d for (c,d,m,p),v in out.items()if c==camera and d!=event and m==mode and p=='primary' and np.isfinite(v[0]).all()]for camera in cs]
  target=np.concatenate([out[(c,event,mode,'primary')][0] for c in cs])
  def scale(y):return (y*W[:,None]).sum((-1,-2))/(2*np.sum(W**2))
  def hit(y):return np.all(y*W[:,None]>0,axis=(-1,-2))
  def rmse(y):return np.mean((y-W[:,None])**2,axis=(-1,-2))**.5
  def pair(d1,d2):
   return np.concatenate([out[(c,d,mode,'primary')] for c,d in zip(cs,[d1,d2])],axis=1)
  bydate={}
  for a,b in itertools.product(*dates):
   q=pair(a,b)
   bydate[a,b]=q
   nights.append(dict(method=mode,d55=a,d81=b,together=int(a==b),hit=int(hit(q[0])),score=scale(q[0]),rms=rmse(q[0]),valid=np.isfinite(q).all((1,2)).sum()))
  print(mode,'usable dates',*[len(q) for q in dates],'shared',sorted(set(dates[0])&set(dates[1])),'target scale',round(scale(target),5),'hits',sum(hit(q[0])for q in bydate.values()),'closer',sum(rmse(q[0])<=rmse(target)for q in bydate.values()))
  labels=sorted(set(dates[0]+dates[1]))
  # Assign the same night to the same fold across sites, interleave dates. Label first by kb81 balance.
  order=sorted(dates[1])+sorted(set(dates[0])-set(dates[1]))
  train=set(order[::2]);test=set(order[1::2])
  assert len(set(dates[0])&test) and len(set(dates[1])&test)
  for tag,mask in [('target',np.arange(len(ix))==0),('strict',(sep>9)&(abs(col-col[0])<.5)&(abs(g-g[0])<1)),('broad',(sep>9)&(abs(col-col[0])<.85)&(abs(g-g[0])<2))]:
   if tag!='target':mask[0]=False
   def pool(labels):
    x=np.concatenate([q[mask]for k,q in bydate.items()if set(k)<=labels])
    return x[np.isfinite(x).all(axis=(1,2))]
   x=pool(train);y=pool(test)
   if not len(x)or not len(y):continue
   rng=np.random.default_rng(9319)
   th=np.quantile(scale(x),.99,method='higher')
   # Sample a whole star observed on a qualifying pair. Resampling does not increase the effective sample.
   z=y[rng.integers(len(y),size=8192)]
   signs=rng.choice([1,-1],size=(len(z),2,1)).repeat(2,axis=1)
   for name,s in [('null',z),('shuffled',z*signs),('injected',z+W[:,None]),('reversed',z-W[:,None]),('wrong',z+np.abs(W[:,None]))]:
    rows.append(dict(method=mode,group=tag,form=name,n_train=len(x),n_test=len(y),calibration=th,scale_reject=np.mean(scale(s)>th),sign_hit=np.mean(hit(s)),closer=np.mean(rmse(s)<=rmse(target))))
 write('trials.csv',rows);write('night.csv',nights)
if __name__=='__main__':null()
