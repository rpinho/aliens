from prep import *
from scipy.stats import binomtest
def test():
 catalog=read('merged')
 true=next(r for r in catalog if r['id']==STAR)
 assert abs(float(true['K'])-10.971)<.0001
 ids={q['id']for q in read('calib_ref')};assert STAR not in ids
 raw=[r for r in read('unwise')if r['primary']=='1'and r['source']in ids|{STAR}and int(r['band'])==2 and abs(float(r['MJDMEAN'])-55589)<10 and float(r['qf'])>.9 and float(r['fracflux'])>.9]
 assert len(raw)==119 and len(set(q['source']for q in raw))==119
 grid={r['id']:r for r in catalog}
 def light(m):return 10**(-float(m)/2.5)
 scale=np.array([float(r['flux'])/light(grid[r['source']]['W2'])for r in raw if r['source']!=STAR])
 norm=np.sqrt(np.prod(np.sort(scale)[58:60]))
 observed=next(float(r['flux'])for r in raw if r['source']==STAR)/norm
 assert abs(observed/light(true['W2'])-float(read('calibration')[2]['ratio']))<1e-9
 def d(r):
  return [float(r[k])-float(true[k]) for k in ('C','A','G')]
 def dist(r):
  c,a,g=d(r);return (c/.1)**2+(a/.75)**2+(g/1.25)**2
 bank=sorted([r for r in catalog if r['group']=='train'and float(r['plx'])>1.5 and all(abs(z)<=u for z,u in zip(d(r),(.4,2,2)))],key=dist)
 near=bank[:31];assert len(bank)==656
 rng=np.random.default_rng(9784)
 out=[]
 for label,anchor in [('optical','G'),('K','K'),('H','H')]:
  ratios=np.array([light(r['W2'])/light(r[anchor])for r in near])
  est=light(true[anchor])*np.median(ratios)
  report=next(q for q in read('performance')if q['anchor']==label and q['mode']=='main'and q['b']=='2')
  assert abs(1-est/observed-float(report['target_fraction']))<1.e-10
  if label=='K':
   assert (1-.7*est/observed)>1-est/observed
   assert (1-est/(1.2*observed))>1-est/observed
  samples=np.median(rng.choice(ratios,size=(8192,31)),axis=1)
  errs=col([r for r in read('held2')if r['mode']=='main'and r['anchor']==label],'err')
  assert len(errs)==688
  a=1-est/observed
  for stress in [1,1.02,1.04,1.1,1.2,1.25]:
   random=1-stress*light(true[anchor])*samples/observed
   # Nonparametric bootstrap training-set medians, not an error propagation model.
   out.append(dict(anchor=anchor,scale=stress,n=len(errs),frac=1-stress*est/observed,p05=np.quantile(random,.05),p95=np.quantile(random,.95),ref_max=1-stress*est*np.exp(errs.max())/observed,adverse=1-stress*(1-float(report['selection'])),above_controls=int(np.sum(errs>=np.log(observed/est)))))
 dump('adversary',out)
def verify():
 out=[]
 for model in sorted(set(r['model']for r in read('motioncheck/gates'))):
  p=[r for r in read('motioncheck/gates')if r['model']==model and r['set']=='all']
  assert len(p)==14
  k=min(min(int(q['cubic']),int(q['fft']))for q in p)
  ci=binomtest(k,107).proportion_ci()
  for m in ('gauss','moment'):
   obs=next((r for r in read('motioncheck/measure')if r['model']==model and r['m']==m),None)
   if obs and model=='mixed':
    y=np.array([float(r['ga_u'if m=='gauss'else 'mo_u'])for r in read('motioncheck/months_object2')])
    f=col(read('motioncheck/mixed'),'f')
    t=col(read('motioncheck/months_object2'),'t')
    s=np.r_[0,0,col(read('motioncheck/neowise'),'vid')%2]
    mu=np.hypot(37.91443128070812,-97.17474150991131)
    beta=np.linalg.lstsq(np.column_stack([np.ones(len(s)),s,f,-mu*f*t]),y,rcond=None)[0][-1]
    assert abs(beta-float(obs['eta']))<1.e-7
   out.append(dict(model=model,m=m,N=107,worst_hits=k,lo=ci.low,hi=ci.high,fp=max(int(z['fp'])for z in p),passed=all(q['strict']=='1'for q in p)))
 dump('bounds',out)
if __name__=='__main__':test();verify()
