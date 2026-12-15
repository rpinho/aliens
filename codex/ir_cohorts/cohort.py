import numpy as np, csv,itertools
from collections import defaultdict
from pathlib import Path
def read(s):return list(csv.DictReader(Path(s+'.csv').open()))
def write(s,rows):
 if not rows:return
 with Path(s+'.csv').open('w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
target='5628404318169472'
pm={r['source_id']:np.array([float(r['pmra']),float(r['pmdec'])]) for r in read('validation_gaia')+read('gaia')}
speed=np.linalg.norm(pm[target]);axis=pm[target]/speed
def matrix(t,orient):
 if len(t)<5 or np.ptp(t)<2.4 or len(set(orient))!=2:return
 u=t.copy()
 for k in (-1,1):
  mask=orient==k;u[mask]-=u[mask].mean()
 i,j=np.triu_indices(len(t),1)
 m=(orient[i]==orient[j])&(abs(t[i]-t[j])>=.8)
 i,j=i[m],j[m]
 if m.sum()<2 or u@u<1:return
 def evaluate(y):
  return np.array([y@(u/(u@u)),np.median((y[...,i]-y[...,j])/(t[i]-t[j]),axis=-1)])
 return evaluate
def test():
 rng=np.random.default_rng(314599)
 t=np.array([0.,.45,.99,1.48,2.01,2.45,2.96])
 sign=np.array([1,-1,1,-1,1,-1,1])
 f=matrix(t,sign)
 shift=rng.normal(0,300,(4096,2))@np.stack((sign,np.ones(len(t))))
 true=speed*t+shift
 assert np.max(abs(f(true)-speed))<1.e-9
 assert matrix(t[:4],sign[:4]) is None and matrix(t,np.ones(7)) is None
 for fraction in (1,.5,-1):
  y=fraction*speed*t+shift+rng.normal(0,8,shift.shape)
  fit=f(y)
  ref=np.linalg.lstsq(np.stack((t,sign,np.ones_like(t))).T,y.T,rcond=None)[0][0]
  assert np.max(abs(ref-fit[0]))<1e-8
  ok=(abs(fit-fraction*speed)<.25*speed).sum(axis=1)
  assert min(ok)>=.99*4096
  print(fraction,ok)
 shuffled=rng.permuted(np.broadcast_to(t,shift.shape),axis=1)
 score=f(shuffled*speed+shift)
 print('random times above 75% of full motion',np.sum(score>.75*speed,axis=1))
 # A random short sequence can align by chance. Check full permutation null, not an artificial count cutoff.
 assert np.max(abs(np.mean(score,axis=1)))<3
def build(tag):
 grouped=defaultdict(list)
 for r in read(tag+'_months'):
  grouped[r['source'],r['method']].append(r)
 return grouped
def calc(rows,which):
 rows=[r for r in rows if which=='all' or which=='late' and r['month']>='2021' or which.startswith('omit') and not r['month'].startswith(which[-4:])]
 t=np.array([float(r['yr2016']) for r in rows]);a=np.array([int(r['orient']) for r in rows])
 f=matrix(t,a)
 if f is None:return
 y=np.array([[float(r['east']),float(r['north'])]for r in rows])@axis
 return f(y)
def main():
 test()
 controls=build('validation')
 bank={r['source'] for r in read('validation_stars')}
 assert target not in bank and len(bank)==67
 gates=[];results=[]
 rng=np.random.default_rng(881727)
 for kind,which in itertools.product(['gauss','moment'],['all','omit2010','omit2014','late']):
  residual=[]
  for key in sorted(bank):
   estimate=calc(controls[key,kind],which)
   if estimate is not None:residual.append(estimate-pm[key]@axis)
  for j,name in enumerate(['least_squares','median']):
   err=np.array(residual)[:,j]
   draws=rng.choice(err,8192)*rng.choice([-1.,1.],8192)
   false=(draws<=-.25*speed).sum();found=(draws<.25*speed).sum()
   ok=len(err)>=30 and (abs(err)<.25*speed).mean()>=.99 and false<81.92 and found>=.99*8192
   gates.append(dict(kind=kind,which=which,name=name,n=len(err),misses=sum(abs(err)>=.25*speed),p90=np.quantile(abs(err),.9),worst=max(abs(err)),false=false,found=found,passed=int(ok)))
 write('gates',gates)
 assert len(gates)==16
 if not any(x['passed'] for x in gates):return
 tgt=build('holdout')
 for g in gates:
  if not g['passed']:continue
  kind=g['kind'];which=g['which'];name=g['name'];z=calc(tgt[target,kind],which)
  if z is None:continue
  r=z[int(name=='median')]
  results.append(dict(kind=kind,which=which,name=name,along=r,ratio=r/speed))
 write('results',results)
 print('passed',len(results))
if __name__=='__main__':main()
