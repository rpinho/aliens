from prep import *
from scipy.optimize import linprog
def check():
 # Independent nonnegative mixture LP, relaxed optical boxes, gridded mixture temperatures up to max.
 rows=[]
 for kind in ['Cent','Allpix','mono']:
  w,l,h,x,r,o=obs(kind)
  m=r>0
  y=x[m]
  # Evaluate the photon responses with a sparse aggregation matrix, separately from bound.py.
  from scipy.sparse import csr_matrix
  M=csr_matrix((r[m],(np.where(m)[0],np.arange(len(y)))))
  k=3.1*np.interp(y,gx,gy)
  star=np.interp(y,aw,surface)*scale/A
  for T in [483.34,581.,610.,627.,630.,684.,822.,1150.]:
   zz=np.r_[np.arange(100,T,40),T]
   B=(y[:,None]/4.9)**-3*(np.expm1(14387.76877/4.9/zz)/np.expm1(14387.76877/y[:,None]/zz))
   templates=np.c_[star,B]
   steps=list(np.arange(0,.3501,.01))+[.08824,.0907,.1111,.1487,.07385,.03852,.015]
   best=np.inf;num=0
   # Solve minimum fractional violation as a linear program in nonnegative weights and slack.
   for e in steps:
    matrix=M@(templates*10.**(-.4*k[:,None]*e))
    aa=np.vstack([matrix/h[:,None],-matrix/l[:,None]])
    q=linprog(np.r_[np.zeros(len(zz)+1),1],A_ub=np.c_[aa,-np.ones(len(aa))],b_ub=np.repeat([1.,-1.],len(h)),bounds=[(0,None)]*(len(zz)+1)+[(None,None)])
    assert q.success
    pred=matrix@q.x[:-1]
    assert abs(q.fun-max(max(pred/h-1),max(1-pred/l)))<1e-6
    if q.fun<best:best=q.fun;arg=e
    num+=q.fun<=0
   rows.append(dict(kind=kind,T=T,min_slack=best,E=arg,count=num))
   if kind!='mono' and T<=627:assert num==0
   if T>=630:assert num>0
 save('relaxed.csv',rows)
def certificate():
 rows=[]
 for z in read('search.csv'):
  T,e,A0,C0=[float(z[q])for q in ['T','e','stellar','cool']]
  w,l,h,x,r,o=obs(z['kind'])
  # A_j normalized in surface flux, reproduce blackbody in SI.
  nu=c.value/(x*1.e-6)
  bbSI=nu**3/np.expm1(hplanck*nu/(k_B.value*T))
  norm=c.value/(5000/T*1.e-6)
  black=bbSI/(norm**3/np.expm1(hplanck*norm/(k_B.value*T)))
  ff=A0*np.interp(x,aw,surface)*scale/A+C0*black
  y=(ff*r*10**(-1.24*e*np.interp(x,gx,gy))).sum(axis=1)
  optical=-2.5*np.log10(y[:2]/3.631e6)
  actual=np.array([float(q['raw_zp'])for q in o])
  mag=optical-np.array([float(q['c'])for q in o])*(optical[0]-optical[1])
  worst=1.25*max(max(y[2:]/h[2:]),max(l[2:]/y[2:]))
  assert abs(worst-float(z['maxfactor']))<.00001 and abs(mag-actual-np.array([float(z['phot_g']),float(z['phot_r'])])).max()<.00001
  rows.append(dict(kind=z['kind'],T=T,worst=worst,optical=max(abs(mag-actual))))
 save('certificate.csv',rows)
if __name__=='__main__':
 hplanck=h.value
 certificate();check()
