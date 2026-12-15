"""Post-look. Split the finite date pool rather than reusing identical nights in train and test."""
from color import *
def check(tag):
 rows=list(csv.DictReader(open('groups'+tag+'.csv')))
 by=defaultdict(dict)
 for r in rows:by[r['group']][r['band']]=r
 ref=defaultdict(list)
 for z in by.values():
  if set(z)!={'gp','rp'}:continue
  a,b=z['gp'],z['rp']
  y=np.array([float(q['target']) for q in (a,b)])
  dt=np.array([float(q['dt']) for q in (a,b)])
  if not np.isfinite(y).all() or np.ptp(dt)>20/1440:continue
  ref[(a['camera'],a['date'])].append((dt.mean(),y,np.array([float(q['pdc']) for q in (a,b)])))
 event=[];nights=[];tmpl=[]
 for c in ('kb55','kb81'):
  e=ref[(c,'2019-09-03')]
  event.extend([x[1] for x in e])
  tmpl.extend([x[2] for x in e])
  d={}
  for (cam,day),u in ref.items():
   if cam!=c or min(abs(k[0]) for k in u)<.6:continue
   d[day]=np.array([min(u,key=lambda q:abs((q[0]-x[0]+.5)%1-.5))[1] for x in e])
  nights.append(d)
 obs=np.array(event);w=np.array(tmpl)
 # randomize train-test membership at the level of UTC dates for both cameras simultaneously
 rng=np.random.default_rng(6919)
 dates=sorted(set().union(*nights))
 ans=[]
 for i in range(100):
  train=set(rng.choice(dates,len(dates)//2,replace=False))
  def gen(mode):
   out=[]
   for d in nights:
    v=np.array([y for k,y in d.items()if (k in train)==mode])
    if len(v)<3:return
    out.append(v[rng.integers(len(v),size=512)])
   return np.concatenate(out,axis=1)
  a,b=gen(True),gen(False)
  if a is None or b is None:continue
  stat=lambda y: np.sum(y*w,axis=(-2,-1))/np.sum(w*w)
  th=np.quantile(stat(a),.99,method='higher')
  orig=stat(b)
  inj=stat(1-(1-b)*(1-w))
  # Reverse both windows in each camera as a decoy. Amplitude alone may fail this.
  bad=stat(1-(1-b)*(1-w[[1,0,3,2]]))
  ans.append((th,np.mean(orig>th),np.mean(inj>th),np.mean(bad>th)))
 assert len(ans)>80
 print(tag,'blocks',len(nights[0]),len(nights[1]),'scale',round(stat(obs),7),'iterations',len(ans),'threshold, held-out FP, injected recovery, reversed recovery',np.round(np.mean(ans,axis=0),6))
 return stat(obs)
if __name__=='__main__':
 rows=list(csv.DictReader(open('block.csv')))
 for tag in ['0linear','1linear','2linear']:
  scale=check(tag);r=next(x for x in rows if (x['method'],x['source'],x['local'])==(tag,'pdc','0'))
  assert np.isclose(float(r['scale']),scale)
