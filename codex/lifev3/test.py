from models import *
from concurrent.futures import ThreadPoolExecutor
def clean(x):return x[np.isfinite(x)]
def evaluate(item):
 i,(cat,width,mode)=item
 row,x,e,m=series(cat,width,mode)
 baseline=clean(m[1:,0]);same=clean(m[0,1:])
 pooled=clean(m[1:,1:].ravel())
 s,t=models(x,cat)
 obs=m[0,0]
 row.update(valid_dates=len(baseline),valid_stars=len(same),pooled=len(pooled),nominal=s[50],lo=s.min(),hi=s.max(),peak_tess=t[50],min_tess=t.min(),max_tess=t.max())
 if not len(baseline)or not len(same)or not np.isfinite(obs)or len(pooled)<3:return row
 assert abs(np.median(m[0,0]+s[50])-m[0,0]-s[50])<1e-10
 # empirical null resampling, preserving an entire visit as one observation
 rng=np.random.default_rng(49748+i)
 N=8192
 test=rng.choice(baseline,N);scramble=rng.choice(pooled,N);cut=np.quantile(scramble,.99)
 scale=np.maximum(.004,np.std(baseline,ddof=1))
 model=rng.choice(s,N);te=rng.choice(t,N)
 z=rng.normal(0,np.hypot(scale,np.sqrt(np.mean(e**2)/len(e))),N)
 row.update(observed=obs,star_rank=int(sum(same>=obs)+1),date_rank=int(sum(baseline>=obs)+1),night_sd=scale,cut=cut,emp_false=np.mean(test>=cut),emp_power=np.mean(test+model>=cut),emp_reversed=np.mean(test-model>=cut),emp_tess=np.mean(test+te>=cut),emp_strong=np.mean(test+model*8>=cut),n_inj_shallower=int(sum(baseline+s[50]<=obs)),gauss_power=np.mean(z+model>=np.quantile(z,.99)),robust_half_false=np.mean(test>=s[50]/2),robust_half_power=np.mean(test+s[50]>=s[50]/2))
 return row
def main():
 matches();tess()
 cases=[(name,width,m)for name in spec for width in ([20,40,80]if name=='TESS'else [20])for m in ['median','trim','raw','odd','even']]
 with ThreadPoolExecutor(3)as pool:rows=list(pool.map(evaluate,enumerate(cases)))
 write('main.csv',rows)
 for r in rows:print(*(str(r[k])for k in ['cat','width','mode','valid_dates','valid_stars']),*(f'{r.get(k,np.nan)*1000:.2f}'for k in ['observed','nominal','peak_tess','night_sd','cut']),round(r.get('emp_power',np.nan),2))
if __name__=='__main__':main()
