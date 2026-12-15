from rates import *
from times import data
from scipy.sparse import csr_matrix
def profile(d):
 raw=[r for name in ['object.csv','long_object.csv']for r in read(name)]
 a=[]
 for v in d:
  z=v.copy()
  for row in z:
   for j in [0,1]:
    good=[r for r in raw if abs(float(r['mjd'])-row[7])<1e-5 and abs(float(r['wavelength'])-row[j])<1e-5]
    assert len(good)==1
    row[9+j]=float(good[0]['epsf'])
  a.append(z)
 return a
def combined(x,w,f,t,r,factor):
 n=len(x);ep=np.log(factor)
 y=np.log(f)-np.log(bb(w,temps[t]))
 k=ext(w.ravel())[r].reshape(n,2)
 I=np.eye(n);O=np.zeros_like(I)
 L=np.diff(np.block([[I,O],[O,I]]),axis=0);L=np.delete(L,n-1,0)
 D=np.tile(np.diff(x),2)
 a=np.repeat(I,2,axis=0);b=-k.reshape(-1,1)*a
 A=np.c_[a,b,np.zeros(n*2)]
 M=np.vstack([A,-A,np.c_[L,-D],np.c_[-L,-D]])
 Z=np.r_[ep+y.ravel(),ep-y.ravel(),np.zeros(len(L)*2)]
 opti=linprog(np.r_[np.zeros(2*n),1],A_ub=csr_matrix(M),b_ub=Z,bounds=[(None,None)]*n+[(0,3)]*n+[(0,None)],method='highs')
 assert opti.success
 s=opti.x[:n];e=opti.x[n:2*n]
 assert np.max(abs(s[:,None]-k*e[:,None]-y))<=ep+1e-7
 assert np.isclose(max(np.max(abs(np.diff(a))/np.diff(x))for a in [s,e]),opti.fun,atol=1e-6)
 return opti.fun
def fastest(name,d):
 x,w,f,kind=samples(d)
 t,r,b=bounds(w,f,1.25)
 if len(t)==0:return dict(method=name,shapes=0)
 scores=[combined(x,w,f,a,c,1.25)for a,c in zip(t,r)]
 j=np.argmin(scores)
 return dict(method=name,shapes=len(t),g=solve(x,*b['g'])[0],ebv=solve(x,*b['ebv'])[0],lnscale=solve(x,*b['lnscale'])[0],joint=scores[j],temp=int(temps[t[j]]),rv=rv[r[j]],below025=sum(np.array(scores)<=.25))
def near():
 a,t,ok,m,b=data()
 out=[]
 for x,v in zip(m,b):
  dt=(t-v)*24
  for cond in [-1,1]:
   j=np.where(ok&(dt*cond>0))[0]
   ind=j[np.argmin(abs(dt[j]))]
   key=a[ind]['camera'],a[ind]['field']
   visit=[a[k]for k in j if abs(t[k]-t[ind])<.015 and (a[k]['camera'],a[k]['field'])==key]
   u=np.median([float(q['mag'])for q in visit])
   out.append(dict(mjd=x,side=cond,closest_hr=dt[ind],cam=key[0],field=key[1],n=len(visit),g=u))
 write('near.csv',out)
 freq=np.array([float(r['dt'])for r in read('timing.csv')])
 assert not np.any(abs(freq)<.5)and sum(abs(freq)<2.5)==2
 write('hashes.csv',[dict(name=p.name,sha=hashlib.sha256(p.read_bytes()).hexdigest())for p in sorted(folder.iterdir())])
if __name__=='__main__':
 d=inputs(True)[ID]
 write('joint.csv',[fastest('aperture',d),fastest('epsf',profile(d))])
 near()
