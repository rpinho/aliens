from season import *
def solve(name,label,x,w,f,fac,c,tol):
 mag,T,R=analytic(x,w,f,fac,c,.25)
 idx=np.argsort(mag)
 idx=idx[mag[idx]<observed+tol+1e-6]
 n=len(x)+1;times=np.r_[x,tm];order=np.argsort(times)
 eye=np.eye(n)
 dist=np.diff(times[order]);A=np.diff(eye[order],axis=0)
 velocity=np.kron(np.eye(2),A)
 obs=np.repeat(eye[:-1],2,axis=0)
 z,err=curve(c)
 count=0;success=False;path=[];gap=None
 for j in idx:
  t,r=T[j],R[j];k=ext(w.ravel())[r];y=np.log(f.ravel()/bb(w.ravel(),temps[t]))
  matrix=np.c_[obs,-obs*k[:,None]]
  Q=np.vstack([matrix,velocity])
  v=np.r_[y,np.zeros(len(velocity))];u=np.r_[np.full(len(y),np.log(fac)),.25*dist,.25*dist]
  params=[(None,None)]*n+[(0.,3.)]*n
  stack=[(0,600)]
  while stack:
   l,h=stack.pop()
   params[-1]=(grid[l],grid[h])
   m=z[t,r,l:h+1]
   b=(m[-1]-m[0])/(grid[h]-grid[l])
   residual=m-b*grid[l:h+1]
   a=(residual.min()+residual.max())/2
   margin=.5*np.ptp(residual)+err[r]+1e-8
   opt=np.r_[-K*eye[-1],b*eye[-1]]
   mat=np.vstack([Q,opt])
   rhs=np.r_[v,observed-a];window=np.r_[u,tol+margin]
   ans=linprog(np.zeros(2*n),A_ub=csr_matrix(np.vstack([mat,-mat])),b_ub=np.r_[rhs+window,-rhs+window],bounds=params,method='highs')
   count+=1
   if not ans.success:
    assert ans.status==2
    continue
   s=ans.x[:n];e=ans.x[n:]
   actual=np.interp(e[-1],grid,z[t,r])-K*s[-1]
   if abs(actual-observed)+err[r]>tol+1.e-6:
    # Tighten upper feasible solution or bisect extinction if missed.
    rr=window.copy();rr[-1]=tol-margin
    inner=linprog(np.zeros(2*n),A_ub=csr_matrix(np.vstack([mat,-mat])),b_ub=np.r_[rhs+rr,-rhs+rr],bounds=params,method='highs')
    if not inner.success:
     assert inner.status==2
     if h-l==1:gap='uncertain';continue
     mid=(l+h)//2;stack.extend([(mid,h),(l,mid)]);continue
    s=inner.x[:n];e=inner.x[n:]
   assert np.max(abs(np.diff(np.stack([s[order],e[order]])))/dist)<=.250001
   success=True
   for ii in order:path.append(dict(mjd=times[ii],lnscale=s[ii],ebv=e[ii],T=temps[t],rv=rv[r]))
   break
  if success:break
 result='yes'if success else gap or 'no'
 return dict(method=name,sample=label,n=n-1,fac=fac,c=c,tol=tol,shapes=len(T),possible_single=len(idx),LPs=count,result=result),path
if __name__=='__main__':
 out=[];paths=[]
 for name in ['aperture','epsf']:
  for label,x,w,f in cases(name):
   for fac in [1.25,1.30]:
    for c in [co,0.]:
     for tol in [.1,.25]:
      q,p=solve(name,label,x,w,f,fac,c,tol)
      paths.extend(dict(id=len(out),**r)for r in p)
      out.append(q)
      print(name,label,fac,c,tol,q['result'],q['LPs'],flush=True)
 write('models.csv',out);write('histories.csv',paths)
