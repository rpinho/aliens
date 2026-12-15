from prep import *
def timeseries(t,lo,hi,P=None):
 # log(Y_i) >= log(lo_i), log(Y_j) <= log(hi_j).
 # any positive log slope L bounds difference by L*distance.
 # conversely max_k (log(lo_k)-L*dist(i,k)) is valid.
 a=np.log(lo);b=np.log(hi)
 D=abs(t[:,None]-t[None,:])
 if P:D=abs(D-P*np.rint(D/P))
 R=np.maximum(0,a[:,None]-b[None,:])
 assert np.all(D[R>0]>0)
 rate=R/np.where(D==0,1,D)
 i,j=np.unravel_index(rate.argmax(),rate.shape)
 m=rate[i,j]
 trial=(a[None,:]-m*D).max(axis=1)
 assert np.all(trial>=a-1.e-10) and np.all(trial<=b+1.e-10)
 assert np.all(abs(trial[:,None]-trial[None,:])<=m*D+1.e-10)
 return m,i,j,D[i,j]
def run():
 t,d,p,w0,a,f=spectra()
 X=[q for q in read('inputs/summer.csv')if q['detector']=='3']
 t=np.r_[t,[float(q['mjd'])for q in X]]
 times,I,count=np.unique(t,return_inverse=True,return_counts=True)
 w,l,hb,x,r,o=obs()
 raw=np.array([float(z['raw_zp'])for z in o])
 ref=read('inputs/thermal.csv')[0]
 rows=[];blocks=[]
 for q in read('variable.csv'):
  amp=read('amplitude'+q['label']+'.csv')
  assert np.array_equal([float(z['mjd'])for z in amp],times)
  y=np.array([float(z['Y'])for z in amp])
  E,s,M=[float(q[u])for u in ['E','s','M']]
  T=float(ref['grain_K'])*(s/A)**.25*(float(ref['M'])/M)**(1/6)
  nu=c.value/(x*1.e-6);f0=c.value/(5000/T*1.e-6)
  dust=(nu/f0)**3*np.expm1(h.value*f0/(k_B.value*T))/np.expm1(h.value*nu/(k_B.value*T))
  continuum=np.interp(x,aw,surface)*s*scale/A
  k=10.**(-1.24*E*np.interp(x,gx,gy))
  star=(continuum*k*r).sum(1);extra=(dust*k*r).sum(1)
  full=star[2:]+y[I]*extra[2:]
  assert np.all((l[2:]<full)&(full<hb[2:]))
  for z in [0.,max(y)]:assert max(abs(ztf(o,star[:2]+z*extra[:2])-raw))<.10
  # Analytic lower/upper intervals free of solver box, strictly positive floor >1e-7
  lower=np.full(len(times),1.e-7);upper=np.full(len(times),np.inf)
  np.maximum.at(lower,I,(l[2:]-star[2:])/extra[2:]);np.minimum.at(upper,I,(hb[2:]-star[2:])/extra[2:])
  assert np.all((lower<y)&(y<upper))
  # Clip unused intervals to [min upper, max lower] to avoid infinite or arbitrary tails. Clipping any feasible series is nonexpansive.
  lower=np.maximum(lower,upper.min()*.9999);upper=np.minimum(upper,lower.max()*1.0001)
  assert np.all((lower>1e-5)&(lower<=upper))
  idx=[0]
  for i in range(1,len(times)+1):
   if i==len(times) or max(lower[idx[-1]:i+1])>min(upper[idx[-1]:i+1]):
    sl=slice(idx[-1],i)
    blocks.append(dict(label=q['label'],first=f'{times[idx[-1]]:.8f}',last=f'{times[i-1]:.8f}',amp=.5*(max(lower[sl])+min(upper[sl])),epochs=i-idx[-1]))
    idx.append(i)
  # independent DP on the same contiguous intervals
  dp=[0]
  for i in range(len(times)):
   dp.append(1+min(dp[j]for j in range(i+1)if max(lower[j:i+1])<=min(upper[j:i+1])))
  assert dp[-1]==len(idx)-1
  m,i,j,dt=timeseries(times,lower,upper)
  P=23.60159224
  f,i2,j2,dt2=timeseries(times,lower,upper,P)
  rg=np.random.default_rng(94);periods=np.exp(rg.uniform(np.log(3),np.log(90),8192))
  n,rp=np.where(lower[:,None]>upper[None,:]);dx=abs(times[n]-times[rp]);dy=np.log(lower[n]/upper[rp])
  freq=[]
  for pp in np.split(periods,64):
   u=pp[:,None]
   D=abs(dx-u*np.rint(dx/u));freq.extend((dy/D).max(1))
  rows.append(dict(label=q['label'],blocks=dp[-1],slope=m,faint=times[j],bright=times[i],dt=dt,periodic=f,dim_phase=times[j2],high_phase=times[i2],dt2=dt2,no_steeper=sum(np.array(freq)<=f)))
 save('slopes.csv',rows);save('blocks.csv',blocks)
if __name__=='__main__':run()
