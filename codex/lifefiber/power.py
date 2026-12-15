"""Post-look conditional sensitivity test. This does not recalibrate the initial score."""
from lines import *
from scipy.linalg import block_diag
from scipy.stats import norm
def estimate(g):
 arr=np.array([(x[0][0,0],x[1][0,0]) for e in visits if (x:=fit(e,g,side=True))is not None])
 return np.average(arr[:,0],weights=1/arr[:,1]),1/np.sqrt(sum(1/arr[:,1]))
hb,sb=estimate(old[-1])
ne,sn=estimate(old[3])
means=[[.259*hb],[ne/3.32,.159*hb],[.105*hb]]
obs=[];pred=[];V=[]
for g,m in zip(fresh(),means):
 for e in visits:
  x=fit(e,g,side=True)
  if x is None:continue
  pred.extend(m);V.append(x[1]);obs.extend(x[0][:,0])
cov=block_diag(*V)
pred=np.array(pred)
q=np.linalg.solve(cov,pred)
snr=np.sqrt(pred@q)
assert len(obs)==7 and np.all(pred>0)
rng=np.random.default_rng(260213)
N=16384
noise=rng.multivariate_normal(np.zeros(len(obs)),cov,size=N)
out=[]
for k in [0,1,3,10]:
 z=(k*pred+noise)@q/snr
 assert abs(np.mean(z)-k*snr)<.05 and abs(z.std()-1)<.05
 out.append(dict(multiplier=k,hb=hb,hberr=sb,ne=ne,neerr=sn,snr=k*snr,obs=np.array(obs)@q/snr,N=N,gt3=int(sum(z>3)),normal_power=norm.sf(3-k*snr)))
write('power.csv',out)
