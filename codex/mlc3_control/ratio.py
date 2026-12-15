from control import *
from scipy.optimize import linprog
def bounds(x,y,u):
 i,j=np.triu_indices(x.shape[-1],k=1)
 dx=x[...,j]-x[...,i];dy=y[...,j]-y[...,i]
 assert np.all(dx>2*u)
 lo=np.maximum(0,np.max((dy-2*u)/(dx+2*u),axis=-1))
 hi=np.min((dy+2*u)/(dx-2*u),axis=-1)
 return lo,hi
def lp(x,y,u):
 low,high=bounds(x,y,u)
 A=np.r_[np.c_[x-u,x*0+1],np.c_[-x-u,x*0-1]]
 b=np.r_[y+u,-y+u]
 for sign,truth in [(1,low),(-1,high)]:
  q=linprog([sign,0],A,b,bounds=[(0,None),(None,None)])
  assert (q.status==2 and low>high) or (q.success and abs(q.x[0]-truth)<1e-6)
def check():
 rng=np.random.default_rng(13513)
 x=np.cumsum(rng.uniform(7,20,(4096,9)),axis=1)
 r=rng.uniform(.9,3.1,(4096,1));y=x*r+35
 X=np.rint(x);Y=np.rint(y)
 lo,hi=bounds(X,Y,.5)
 assert np.all((lo<=r[:,0])&(hi>=r[:,0]))
 a,b=bounds(X,Y[:,rng.permutation(9)],.5);assert sum(a<=b)==0
 print('4096 injections, zero scrambled acceptances')
def test():
 check()
 raw=json.load(open('prior.json'))['cadences'][0]
 peaks=sorted(raw['T4'],key=lambda q:q['scan'])
 x=np.array([r['f_found']for r in peaks[:6]]+[r['track_f_wide'] for r in raw['T1a']['per_on']])
 x=(x-1351.623638)*1.e6/abs(df)
 y=-np.array([101,85,68,51,35,19,-7,-46,-84],float)
 assert np.max(abs(np.diff(x)-np.round(np.diff(x))))<1.e-6
 x=np.rint(x-x[0]);y-=y[0]
 print('paired bin shifts',x,y)
 for sub in [slice(6),slice(6,9),slice(None)]:
  a=x[sub];b=y[sub]
  for u in [.5,1.,2.]:
   q=bounds(a,b,u);lp(a,b,u)
   print(sub,u,*q)
  for r in [1.,1724970630/1351623638,2.,2.5,3.,np.polyfit(a,b,1)[0]]:
   err=b-r*a;need=np.ptp(err)/2/(1+r)
   print('slope and minimum joint per-bin tolerance',r,need)
if __name__=='__main__':test()
