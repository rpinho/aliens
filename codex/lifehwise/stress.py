from tied import *
from verify import planck,scale
from scipy.optimize import linprog
def continuous():
 z,zp,A,zero,m,cryo=measurements('both')
 rows=[]
 trials=[('first',cryo[0]),('second',cryo[1]),('allwise',measurements('allwise')[-1][0])]
 # At fixed solid angle the Planck function grows monotonically with T.
 # For every bin use flux lower bound from left edge and upper from right.
 T=np.arange(100,1601)
 src=[]
 for b in ['W1','W2','W3','W4']:
  w,r,_=np.loadtxt(b+'.txt').T
  q=r/w*np.gradient(w)*np.r_[.5,np.ones(len(w)-2),.5]
  q/=q.sum()
  atten=10**(-.4*3.1*.016*np.interp(w,ww,law))
  src.append((bb(w,T[:,None])*atten)@q)
 S=np.array(src).T
 assert np.all(np.diff(S,axis=0)>0)
 for n,y in trials:
  for s in [1.,.95,1.05]:
   for sig in [.05,.1,.2]:
    mid=zero*10**(-.4*y);eps=10**(.4*np.array([sig,sig,max(sig,.1),.2]))
    low=mid/eps-A[:,0]*s;high=mid*eps-A[:,0]*s
    lo=np.maximum(0,(low/S[1:]).max(1))
    hi=(high/S[:-1]).min(1)
    exact=np.maximum(0,(low/S).max(1))<=(high/S).min(1)
    N=np.count_nonzero(lo<=hi)
    rows.append(dict(which=n,star=s,tol=sig,possible_bins=N,example_integer=np.sum(exact)))
 write('continuous.csv',rows)
def limits():
 rows=[];stress=[]
 for tol in [.05,.1]:
  joined,dates=grouped('both',1.,tol,0)
  full=joined+[modern(1.,1.25)]
  a,b=addmod(*combine(joined),1.,1.25)
  idx=matched(a,b)
  for i in idx:
   # Peak and last witness, allow all intervening historical amplitudes.
   aa,cc=iw[i],ic[i]
   t,k=warm[i],cool[i];lo=a[i];hi=b[i]
   def R(w,X,Y):
    low=np.maximum(0,((X-hi*w[:,cc])/w[:,aa]).max(1))
    high=((Y-lo*w[:,cc])/w[:,aa]).min(1)
    return low,high
   ranges=[R(A,x,y)for n,A,x,y in full]
   wmin,wmax=np.concatenate([l for l,h in ranges]),np.concatenate([h for l,h in ranges])
   last=np.argmax(dates)
   assert abs(dates[last]-60320)<1
   star=1.
   def lum(x,B):return x*(t/4500)**4/(scale*planck(5000/t,t))+B*(k/4500)**4/(scale*planck(5000/k,k))
   rows.append(dict(tol=tol,T=t,C=k,last_min=wmin[last],last_max=wmax[last],modern_min=wmin[-1],modern_max=wmax[-1],overlast=wmin[-1]/wmax[last],overpeak=wmin[-1]/wmax[:-2].max(),energy_low=lum(wmin[-1],lo),energy_high=lum(wmax[-1],hi),steady_possible=int(max(wmin)<=min(wmax))))
  # Independent LP over actual bands, testing both feasible and excluded cases.
  rng=np.random.default_rng(2407)
  test=np.r_[rng.choice(idx,32,replace=False),rng.choice(np.setdiff1d(np.arange(len(a)),idx),48,replace=False)]
  for i in test:
   Aall=[];L=[];U=[];j=0
   for key,A,x,y in full:
    for l,h in zip(x,y):
     Q=np.zeros((len(l),len(dates)+2));Q[:,j]=A[:,iw[i]];Q[:,-1]=A[:,ic[i]]
     Aall.append(Q);L.extend(l);U.extend(h);j+=1
   M=np.vstack(Aall)
   p=linprog(np.zeros(j+1),A_ub=np.vstack([M,-M]),b_ub=np.r_[U,-np.array(L)],method='highs')
   assert p.success==(i in idx),(i,p.status,p.message)
   stress.append(dict(tol=tol,T=warm[i],C=cool[i],feasible=int(p.success)))
 write('limits.csv',rows);write('lp.csv',stress)
def predictions():
 out=[]
 for q in read('solutions.csv'):
  if q['star']!='1'or q['off']!='0':continue
  w=np.array([6.,10.,15.,22.])
  val=curves(w)
  i=temp_index(int(q['tw']));j=temp_index(int(q['tc']))
  flux=val[0]+float(q['modern'])*val[i]+float(q['cold'])*val[j]
  out.append(dict(tol=q['tol'],T=q['tw'],C=q['tc'],**{f'F{int(l)}':x for l,x in zip(w,flux)}))
 write('forecast.csv',out)
if __name__=='__main__':continuous();limits();predictions()
