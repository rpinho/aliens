from replace import *
from short import direct
from scipy.sparse import csr_matrix
def study(d,name,factor):
 x,w,f,p=samples(change(d,name,'234'));tx,measure,_=optical_obs()
 # Use all possible shape/law combinations surviving constraints outside all affected frames.
 A,M,n=design(tuple(x))
 a,b,u,v,err=lines('PS1')
 out=[];hist=[]
 for mode,weights in [('D6',(0.,-1.)),('D3',(1.,0.)),('split',(.5,-.5)),('all',(.5,-.5))]:
  effect=np.outer((p==3)if mode=='all'else abs(x-61069.66197)<.004,np.array(weights)).ravel()
  # Restrict to active frames; ensure sign convention: adjusted data = input * exp(effect * gain).
  assert np.sum(effect!=0)==(32 if mode=='all'else 6 if mode=='split' else 3)
  unchanged=~np.any(effect.reshape(-1,2)!=0,axis=1)
  tt,rr,_=bounds(w[unchanged],f[unchanged],factor)
  for cap in [.25,.50]:
   lo=hi=np.inf;winner=None
   for T,R in zip(tt,rr):
    y=np.log(f)-np.log(bb(w,temps[T]));k=ext(w.ravel())[R]
    B=np.c_[A,-A*k[:,None],-effect]
    I=np.eye(n)[-2:]
    C=np.c_[-2.5/np.log(10)*I,I*b[T,R,:,None],np.zeros(2)]
    mid=np.r_[y.ravel(),measure-a[T,R]]
    mat=csr_matrix(np.vstack([np.c_[M[:,:-1],np.zeros(len(M))],B,C,-B,-C]))
    for sign in [1,-1]:
     margin=np.r_[np.full(len(k),np.log(factor)),.1+sign*u[T,R]]
     h=np.r_[-M[:,-1]*cap,margin+mid,margin-mid]
     ans=linprog(np.r_[np.zeros(2*n),1],A_ub=mat,b_ub=h,bounds=[(None,None)]*n+[(0,3)]*n+[(0,None)],method='highs')
     if not ans.success:
      assert ans.status==2
      break
     if sign==1:lo=min(lo,ans.fun)
     if ans.fun>=hi:break
     s=ans.x[:n];e=ans.x[n:2*n]
     mag=np.array([np.interp(z,eg,a0)for a0,z in zip(v[T,R],e[-2:])])-2.5/np.log(10)*s[-2:]
     if np.max(abs(mag-measure)+err[R])<=.100001:
      hi=ans.fun;winner=(s,e,T,R);break
     assert sign==1
   if winner is not None:
    s,e,T,R=winner
    corrected=f*np.exp(effect.reshape(-1,2)*hi)
    actual=bb(w,temps[T])*np.exp(s[:-2,None]-ext(w.ravel())[R].reshape(w.shape)*e[:-2,None])
    errmax=max(np.max(actual/corrected),np.max(corrected/actual))
    assert errmax<=factor+1e-6 and np.max(abs(direct(dict(T=temps[T],rv=rv[R]),s[-2:],e[-2:],'PS1')-measure))<=.100001
    dates=np.r_[x,tx];order=np.argsort(dates)
    assert np.max(abs(np.diff([s[order],e[order]]))/np.diff(dates[order]))<=cap+1e-6
    for j in order:hist.append(dict(method=name,factor=factor,mode=mode,cap=cap,T=temps[T],rv=rv[R],time=dates[j],lnscale=s[j],ebv=e[j],log_gain=hi))
   row=dict(method=name,factor=factor,mode=mode,cap=cap,eligible=len(tt),min_ratio=np.exp(lo),verified_ratio=np.exp(hi))
   out.append(row);print(row,flush=True)
 return out,hist
if __name__=='__main__':
 data=inputs(True)[ID]
 out=[];hist=[]
 for name,d in [('aperture',data),('epsf',profile(data))]:
  for f in [1.25,1.30]:
   rows,h=study(d,name,f)
   out+=rows;hist+=h
 write('models.csv',out);write('histories.csv',hist)
