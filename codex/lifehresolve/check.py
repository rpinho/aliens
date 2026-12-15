from model import *
from scipy.stats import norm
def compare():
 assert len(set(f['sha256']for f in frame))==len(frame)
 cat={r['obs_id']+'.fits.gz':r for r in read('queries/field') if r['access_url'].endswith('.gz')}
 for i,h in enumerate(images['headers']):
  if not frame[i]['band'].startswith('K'):continue
  row=cat[frame[i]['file']]
  w=WCS(fits.Header.fromstring(h.decode()))
  assert abs(w.wcs.crval[0]-float(row['s_ra']))<.001 and abs(w.wcs.crval[1]-float(row['s_dec']))<.001
  assert frame[i]['url']==row['access_url']
 j=[q for q in read('windows.csv')if int(q['lo'])==90]
 assert j[0]['start']=='2026-12-25' and next(r['mid']for r in j if r['two']=='1')=='2028-08-27'
 rng=np.random.default_rng(842219)
 q=read('flux.csv');s=next(r for r in q if r['total']=='15'and r['star_cap']=='12.88')
 a=rng.standard_normal(131072)
 sig=float(s['noise95'])
 assert abs(float(s['min460'])/sig-5-norm.ppf(.95))<.001
 assert abs(np.mean(a+float(s['min460'])/sig>5)-.95)<.004
 # Separate cross-fit registration perturbations and visit-shuffled nulls.
 field=read('controls.csv');out=[]
 for b in ('K991217','K000921'):
  for method in ('gauss','moment'):
   rows=[q for q in field if q['b']==b and q['m']==method and float(q['snr'])>=40]
   v=np.array([float(r['signed'])for r in rows if float(r['frac'])==0])
   w=np.array([float(r['signed'])for r in rows if float(r['frac'])==.30])
   z=np.array([float(r['signed'])for r in rows if float(r['frac'])==.40])
   assert len(v)==len(w)==len(z)
   good=np.isfinite(w)
   # Randomly assign an injected displacement increment to a different noise realization.
   x=rng.choice(v,32768);a=rng.choice((w-v)[good],32768)
   sign=rng.choice([-1,1],len(x))
   out.append(dict(b=b,m=method,n=len(v),signflip=np.mean(sign*x>.12),swap=np.mean(x+a>.12),oppose=np.mean(x-a>.12),n30=good.sum(),drop30=(~good).sum()))
 save('stress',out)
if __name__=='__main__':compare()
