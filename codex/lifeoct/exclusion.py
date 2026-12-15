import numpy as np, csv,datetime as dt
from scipy.linalg import solve_triangular
from scipy.stats import norm
from urllib.parse import urlparse,parse_qs
def read(p):return list(csv.DictReader(open(p)))
def check():
 intervals=[]
 for r in read('archive.csv'):
  p=parse_qs(urlparse(r['url']).query);intervals.append((p['start_date'][0],p['end_date'][0],int(r['rows'])))
 intervals.sort();assert all(a[1]==b[0]for a,b in zip(intervals,intervals[1:]))
 for a,b,n in intervals:assert sum(a<=r['date']<b for r in read('photo.csv'))==n
 for r in read('photo.csv'):
  t=dt.datetime(1970,1,1)+dt.timedelta(days=float(r['jd'])-2440587.5)
  assert abs((t-dt.datetime.fromisoformat(r['date'])).total_seconds())<70
 print('dates and row counts passed',len(intervals))
def test(rows,sig,tag):
 t,d,e,u=np.array([[float(r[k]) for r in rows]for k in ['t','delta','sigma','base_err']])
 lengths=read('window.csv')
 times=np.array([float(r['bjd'])for r in lengths]);T=abs(t[:,None]-times[None,:])
 M=-2.5*np.log10(1-.011*np.clip((.4375-T)/.18,0.,1.))
 g=[r['group']for r in rows];n=[(r['group'].split('_')[0],r['night'])for r in rows]
 def Z(q):return np.array([[i==j for j in sorted(set(q))]for i in q],float)
 F=np.c_[np.diag(e),sig*Z(n),u[:,None]*Z(g)]
 L=np.linalg.cholesky(F@F.T)
 A=solve_triangular(L,M,lower=True);w=np.linalg.norm(A,axis=0)
 H=A/np.where(w>0,w,1)
 score=solve_triangular(L,d,lower=True)@H
 x=w-score
 rng=np.random.default_rng(775)
 null=solve_triangular(L,F@rng.normal(size=(F.shape[1],8192)),lower=True).T@H
 if tag=='base':
  assert np.max(abs(score-[float(r['score'])for r in lengths]))<2e-5
  assert np.allclose(w,[float(r['expected'])for r in lengths],atol=2e-5)
  assert sum(np.any(T<.4375,axis=0))==230
  analytic=np.where(w>0,norm.sf(3.196-w),0.)
  print('analytic recovery avg,max',round(analytic.mean(),5),round(analytic.max(),5))
  # Inject full signals via the raw magnitude vector, no score shortcut.
  ids=rng.integers(len(times),size=8192)
  noise=F@rng.normal(size=(F.shape[1],len(ids)));k=solve_triangular(L,M[:,ids]+noise,lower=True)
  fresh=np.sum(k*H[:,ids],axis=0);strong=np.sum(solve_triangular(L,M[:,ids]*12+noise,lower=True)*H[:,ids],axis=0)
  assert np.allclose(fresh,w[ids]+np.sum(solve_triangular(L,noise,lower=True)*H[:,ids],axis=0))
  print('raw recovery',sum(fresh>3.196),len(ids),'strong using >1 expected score',sum((strong>3.196)&(w[ids]>1)),sum(w[ids]>1))
  assert (strong[w[ids]>1]>3.196).all()
  f=open('exclude.csv','w');q=csv.writer(f);q.writerow(['time','expected','measured','shortfall','one_sided'])
  for v in zip(times,w,score,x,norm.sf(x)):q.writerow(np.round(v,7))
  f.close()
  for a in [.95,.99]:
   emp=(-null[:,w>0]>norm.ppf(a)).mean()
   assert abs(emp-(1-a))<.003
   print('pointwise error for',a,round(emp,5))
 mask=(x>norm.ppf(.95))
 print(tag,'95 and 99',sum(mask),sum(x>norm.ppf(.99)),'largest shortfall',round(x.max(),4),'global 99%',round(np.quantile((-null).max(1),.99),4))
 return mask
check();r=read('epochs.csv')
keep=test(r,.004,'base');keep&=test(r,.008,'double')
for who in sorted(set(a['group'].split('_')[0]for a in r)):
 keep&=test([a for a in r if not a['group'].startswith(who+'_')],.004,'omit'+who)
print('95 survive all checks',sum(keep))
