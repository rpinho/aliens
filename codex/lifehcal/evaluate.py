from compare import *
from scipy.sparse import csr_matrix
from scipy.optimize import linprog
eg=np.linspace(0,3,601)
def optical_obs():
 a=[r for r in read('measure.csv')if r['method']=='psf']
 return [np.array([float(q[k])for q in a])for k in ['t','raw_zp','c']]
@lru_cache
def curves(band):
 p=Table.read('pass/'+band+'.xml',format='votable')
 w=np.asarray(p['Wavelength'])*1.e-4
 weight=np.asarray(p['Transmission'])/w
 weight*=.5*(np.r_[0,np.diff(w)]+np.r_[np.diff(w),0]);weight/=weight.sum()
 b=bb(w[None,:],temps[:,None])*weight
 v=ext(w)
 assert np.all(weight>=0)
 mag=np.stack([-2.5*np.log10((b@np.exp(-k[:,None]*eg))/3.631e6) for k in v],axis=1)
 return mag,v[:,weight>0]
@lru_cache
def lines(mode):
 _,_,co=optical_obs()
 names=['g','r']if mode=='PS1'else ['ZTF.g','ZTF.r']
 (g,kg),(r,kr)=[curves(v)for v in names]
 co=co if mode=='PS1' else np.zeros(2)
 w=np.eye(2)-co[:,None]*np.array([1,-1])
 vals=np.einsum('ij,jabc->abic',w,np.stack([g,r]))
 # d mag/dE is log-weighted mean extinction; second derivative bounded by range²/4.
 acc=2.5/np.log(10)*np.stack([np.ptp(kg,axis=1)**2,np.ptp(kr,axis=1)**2])/4
 err=(abs(w)@acc).T*(eg[1]-eg[0])**2/8
 slope=(vals[:,:,:,-1]-vals[:,:,:,0])/3
 z=vals-eg*slope[:,:,:,None]
 intercept=(z.max(3)+z.min(3))*.5
 uncertainty=np.ptp(z,axis=3)*.5+err[None,:,:]+1.e-9
 return intercept,slope,uncertainty,vals,err
@lru_cache
def design(x):
 tx,_,_=optical_obs()
 d=np.r_[x,tx]
 n=len(d)
 A=np.repeat(np.eye(n)[:-2],2,axis=0)
 diff=np.diff(np.eye(n)[np.argsort(d)],axis=0)
 s=np.kron(np.eye(2),diff)
 return A,np.c_[np.vstack([s,-s]),-np.tile(np.diff(np.sort(d)),4)],n
def system(x,w,f,t,r,factor,mode):
 A,M,n=design(tuple(x))
 y=np.log(f)-np.log(bb(w,temps[t]));k=ext(w.ravel())[r]
 B=np.c_[A,-A*k[:,None],np.zeros(len(k))]
 a,b,u,v,err=lines(mode)
 zz=optical_obs()[1]-a[t,r]
 I=np.eye(n)[-2:]
 C=np.c_[-2.5/np.log(10)*I,I*b[t,r,:,None],np.zeros(2)]
 mid=np.r_[y.ravel(),zz]
 mat=csr_matrix(np.vstack([M,B,C,-B,-C]))
 def test(limit,outer=True):
  spread=limit+(1 if outer else -1)*u[t,r]
  if np.any(spread<0):return None
  margin=np.r_[np.full(len(k),np.log(factor)),spread]
  h=np.r_[np.zeros(len(M)),margin+mid,margin-mid]
  ans=linprog(np.r_[np.zeros(2*n),1],A_ub=mat,b_ub=h,bounds=[(None,None)]*n+[(0,3)]*n+[(0,None)],method='highs')
  if not ans.success:
   assert ans.status==2
   return None
  s=ans.x[:n];e=ans.x[n:2*n]
  assert np.max(abs(s[:-2,None]-k.reshape(-1,2)*e[:-2,None]-y))<=np.log(factor)+1e-6
  pred=np.array([np.interp(z,eg,a)for a,z in zip(v[t,r],e[-2:])])-2.5/np.log(10)*s[-2:]
  residual=abs(pred-optical_obs()[1])+err[r]
  return ans.fun,residual,ans.x
 return test
def scan(name,d,factor,mode):
 x,w,f,kind=samples(d)
 ti,ri,a=bounds(w,f,factor)
 rows=[];states={}
 for t,r in zip(ti,ri):
  test=system(x,w,f,t,r,factor,mode)
  for limit in [.10,.25]:
   result=test(limit)
   hi=lo=np.inf
   if result is not None:
    lo=result[0]
    if max(result[1])<=limit:hi=lo
    else:
     result=test(limit,False)
     if result is not None:
      hi=result[0]
      assert max(result[1])<=limit+1e-6
   if np.isfinite(hi)and (limit not in states or hi<states[limit][0]):states[limit]=(hi,result[2],t,r)
   rows.append(dict(method=name,factor=factor,band=mode,limit=limit,T=temps[t],rv=rv[r],lower=lo,upper=hi))
 samples_out=[]
 for limit,(speed,path,t,r)in states.items():
  dates=np.r_[x,optical_obs()[0]]
  n=len(dates)
  for j in np.argsort(dates):
   samples_out.append(dict(method=name,factor=factor,band=mode,limit=limit,T=temps[t],rv=rv[r],speed=speed,time=dates[j],lnscale=path[j],ebv=path[n+j]))
 return rows,samples_out
def main():
 d=inputs(True)[ID]
 out=[];hist=[];score=[]
 for mode in ['PS1','native']:
  for name,arg in [('aperture',d),('epsf',profile(d))]:
   for factor in [1.25,1.30]:
    rows,wit=scan(name,arg,factor,mode)
    out+=rows;hist+=wit
    for limit in [.10,.25]:
     g=[r for r in rows if r['limit']==limit]
     lo=np.array([r['lower']for r in g]);hi=np.array([r['upper']for r in g])
     print(mode,name,factor,limit,min(lo),min(hi),flush=True)
     for bound in [.196,.25,.5,1.]:
      score.append(dict(method=name,factor=factor,band=mode,limit=limit,cap=bound,n=len(g),possible=sum(lo<=bound),certified=sum(hi<=bound),low_best=min(lo),upper_best=min(hi)))
 write('bounds.csv',out);write('schedule.csv',hist);write('results.csv',score)
if __name__=='__main__':main()
