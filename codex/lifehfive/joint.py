from season import *
def direct(t,r,s,e,c):
 def flux(key):
  a=Table.read('pass/'+key+'.xml',format='votable')
  w=np.asarray(a['Wavelength'])*1.e-4
  b=np.asarray(a['Transmission'])/w
  k=ext(w)[r]
  model=bb(w,temps[t])*np.exp(s[:,None]-k[None,:]*e[:,None])
  return np.trapezoid(model*b,w,axis=1)/np.trapezoid(b,w)
 i=flux('i');z=flux('r')
 return -2.5*np.log10(i*(z/i)**(-c)/3.631e6)
def test(meth,fac,tol,drop,variant):
 _,x,w,f=next(z for z in cases(meth)if z[0]=='summer26')
 rows=read('optical.csv')[:4 if drop else 5]
 m=len(rows);n=len(x)+m
 dates=np.r_[x,[float(q['mjd'])for q in rows]];order=np.argsort(dates)
 c=np.array([float(q['coeff'])for q in rows])*(variant!='no_color')
 target=np.array([float(q['ap'if variant=='ap'else 'mag'])for q in rows])
 T,R,_=bounds(w,f,fac)
 if not drop:
  lo,t0,r0=analytic(x,w,f,fac,float(c[-1]),.25)
  assert np.array_equal(T,t0)and np.array_equal(R,r0)
  ix=np.argsort(lo);ix=ix[lo[ix]<=target[-1]+tol+1.e-7]
 else:ix=np.arange(len(T))
 eye=np.eye(n);pair=np.repeat(eye[:-m],2,axis=0)
 delta=np.diff(dates[order])
 vel=np.kron(np.eye(2),np.diff(eye[order],axis=0))
 count=0;unresolved=0
 result=dict(method=meth,factor=fac,tol=tol,drop=int(drop),variant=variant,shapes=len(T),after_filter=len(ix))
 for j in ix:
  t,r=T[j],R[j]
  k=ext(w.ravel())[r];y=np.log(f.ravel()/bb(w.ravel(),temps[t]))
  matrix=np.c_[pair,-pair*k[:,None]]
  Q=np.vstack([matrix,vel]);v=np.r_[y,np.zeros(len(vel))]
  u=np.r_[np.full(len(y),np.log(fac)),.25*delta,.25*delta]
  spectra=np.stack([curve(a)[0][t,r]for a in c])
  err=np.array([curve(a)[1][r]for a in c])
  stack=[(np.zeros(m,dtype=int),np.full(m,600,dtype=int))]
  while stack:
   lo,hi=stack.pop()
   slope=(spectra[np.arange(m),hi]-spectra[np.arange(m),lo])/(grid[hi]-grid[lo])
   residual=[s[aa:bb+1]-d*grid[aa:bb+1]for s,d,aa,bb in zip(spectra,slope,lo,hi)]
   mid=np.array([.5*(max(z)+min(z))for z in residual])
   wid=np.array([.5*np.ptp(z)for z in residual])+err+1e-8
   I=eye[-m:];mat=np.vstack([Q,np.c_[-K*I,slope[:,None]*I]])
   rhs=np.r_[v,target-mid];bound=[(None,None)]*n+[(0.,3.)]*len(x)+list(zip(grid[lo],grid[hi]))
   for sign in [1,-1]:
    win=np.r_[u,tol+sign*wid-1e-7*(sign<0)]
    count+=1
    p=linprog(np.zeros(2*n),A_ub=csr_matrix(np.vstack([mat,-mat])),b_ub=np.r_[rhs+win,-rhs+win],bounds=bound,method='highs')
    if p.success:
     s=p.x[:n];e=p.x[n:]
     pred=np.array([np.interp(z,grid,a)for z,a in zip(e[-m:],spectra)])-K*s[-m:]
     if np.max(abs(pred-target)+err)>tol+1e-8:
      assert sign==1
      continue
     speed=np.max(abs(np.diff(np.stack([s[order],e[order]])))/delta)
     worst=np.exp(abs(matrix@p.x-y).max())
     gap=abs(direct(t,r,s[-m:],e[-m:],c)-target).max()
     assert worst<=fac+1e-6 and speed<=.250001 and gap<=tol+1e-8
     return dict(**result,feasible='yes',LP=count,T=temps[t],rv=rv[r],worst=worst,delta=gap),[dict(mjd=dates[i],s=s[i],e=e[i])for i in order]
    assert p.status==2
    if sign==1:break
    pos=np.argmax((hi-lo>1)*wid)
    if hi[pos]-lo[pos]<=1:unresolved+=1;break
    b=(hi[pos]+lo[pos])//2
    low=lo.copy();high=hi.copy();low[pos]=b;high[pos]=b
    stack.extend([(low,hi),(lo,high)])
 return dict(**result,feasible='uncertain'if unresolved else 'no',LP=count,T='',rv='',worst='',delta=''),[]
def run(method):
 rows=[]
 for factor in [1.25,1.30]:
  for tol in [.1,.25]:
   for drop in [False,True]:
    for variant in ['psf','ap','no_color']:
     q,hist=test(method,factor,tol,drop,variant)
     rows.append((q,hist))
     print(method,factor,tol,drop,variant,q['feasible'],q['LP'],flush=True)
 return rows
if __name__=='__main__':
 from multiprocessing import Pool
 with Pool(2)as p: a,b=p.map(run,['aperture','epsf'])
 write('joint.csv',[r for r,h in a+b])
 write('histories.csv',[dict(j=j,**q)for j,(r,h)in enumerate(a+b)for q in h])
