from assess import *
from scipy.interpolate import interp1d
from astropy.stats import mad_std
def test():
 allobs=json.loads(Path('files.json').read_text())
 old={r['file']for p in ['previous','previous12']for r in json.loads(Path(p+'.json').read_text())}
 assert len({r['file']for r in allobs})==120 and not set(r['file']for r in allobs)&old
 K={(r['release'],r['obs_id'],r['d'])for r in allobs}
 for r in allobs:assert (r['release'],r['obs_id'],r['d']+3 if r['d']<4 else r['d']-3)in K
 A=read('gate');B=read('decisions')
 allowed={q['b']for q in A if q['group']=='bright'and q['passed']=='1'}
 assert all(q['detector']in allowed for q in read('object'))
 assert '5'not in allowed and '4'in allowed
 assert all(float(q['sensitivity'])>=.80 and float(q['null'])<.05 and int(q['n'])>=30 for q in A if q['passed']=='1')
 M=source('field')
 d=source('object')
 w,z,_=np.loadtxt('W1.txt').T
 def integrate2(x,j):
  u=x[:,0];y=x[:,j]
  Y=np.exp(interp1d(np.log(u),np.log(y))(np.log(np.clip(w,min(u),max(u)))))
  return np.trapezoid(z*Y/w,w)/np.trapezoid(z/w,w)
 stars=[]
 for (b,k),r in M.items():
  if b==4 and 'bright'in group(k,b) and (z0:=periods(r,b)):stars.append(z0)
 assert len(stars)==76
 res=[]
 result=next(q for q in B if q['b']=='4'and q['correction']=='0'and q['slope']=='0'and q['method']=='linear'and q['central']=='0'and q['group']=='bright')
 rng=np.random.default_rng(464444)
 for j,label in [(1,'ap'),(2,'ps')]:
  def ratio(r):
   return integrate2(r[0],j)/integrate2(r[1],j)
  target=ratio(periods(d[4,ID],4));K=np.array([ratio(r)for r in stars])
  reference=np.median(K);value=target/reference
  assert abs(value-float(result[label]))<1e-8
  N=16384
  vals=target/np.median(K[rng.integers(len(K),size=(N,len(K)))],axis=1)
  l,h=np.quantile(vals,[.005,.995])
  res.append(dict(method=label,n=len(K),raw=target,cal=reference,ratio=value,lo=l,hi=h,median_error=mad_std(K/reference),n_over=np.sum(K>target)))
 save('repeat',res)
if __name__=='__main__':test()
