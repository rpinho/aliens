from inject import *
from scipy.stats import rankdata
def read(f):return list(csv.DictReader(open(f)))
allrows=read('subset.csv')+read('surface_inject.csv')
pooled=[]
for ap,mode in sorted(set((x['aperture'],x['mode'])for x in allrows)):
 a=[r for r in allrows if r['aperture']==ap and r['mode']==mode]
 for h,p in sorted(set((int(r['hours']),float(r['period']))for r in a)):
  q=[r for r in a if int(r['hours'])==h and float(r['period'])==p]
  assert len(q)==2 and set(r['fold']for r in q)=={'0','1'}
  out=dict(aperture=ap,mode=mode,hours=h,period=p,dates=sum(int(x['ntest'])for x in q),event_hits_in_two_folds=sum(int(x['target_hit'])for x in q))
  for name in ['noise','signal','half','blue','bright','as_shallow']:
   out[name]=sum(round(float(x[name])*int(x['ntest']))for x in q)
  pooled.append(out)
write('pooled.csv',pooled)
def score(d,x):
 a=rankdata(d);b=rankdata(x)
 return ((a-a.mean())@(b-b.mean()))/(np.linalg.norm(a-a.mean())*np.linalg.norm(b-b.mean()))
# Matched controls jump in apparent brightness with instrumental magnitude.
rows=[];R=np.random.default_rng(30711)
series=[]
for ap,b in itertools.product(apertures,BAND):
 s=[r for r in read('nearest.csv')if r['aperture']==ap and r['band']==b]
 series.append(dict(ap=ap,b=b,controls=sorted(s,key=lambda r:r['id'])))
assert all([x['id']for x in a['controls']]==[x['id']for x in series[0]['controls']]for a in series)
n=len(series[0]['controls'])
perms=R.random((32768,n)).argsort(axis=1)
a=np.array([float(x['mag'])for x in series[0]['controls']])
def unit(x):
 r=rankdata(x);return (r-r.mean())/np.linalg.norm(r-r.mean())
y=unit(a)
r=np.stack([unit([float(x['delta'])for x in s['controls']])for s in series])
obs=abs(r@y);mx=abs(y[perms]@r.T).max(axis=1)
for s,q in zip(series,obs):
 rows.append(dict(aperture=s['ap'],band=s['b'],N=n,rho_abs=q,exceed6=np.sum(mx>=q-1e-12),permutations=len(perms)))
write('scramble.csv',rows)
