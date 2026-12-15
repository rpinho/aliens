import numpy as np, csv
from pathlib import Path
from scipy.sparse import dia_matrix
exec(Path('predict.py').read_text().split('rows=[]')[0])
for h,a,ee in tests:
 for k in [h]+ee:
  m=d[k+'MASK'];R=d[k+'R'];w=d[k+'WAVE'];f=d[k+'FLUX'];iv=d[k+'IVAR']
  A=dia_matrix((R,np.arange(5,-6,-1)),shape=(len(w),len(w))).tocsr()
  for x in [a,a*WR]:
   ii=np.where((abs(w-x)<18)&(m==0)&(iv>0))[0]
   ii=ii[(ii>=5)&(ii<len(w)-5)]
   j=np.argmin(abs(w-x));q=A[:,[j]].toarray()[:,0]/.8
   B=np.array([w*0+1,w-x,q])[:,ii].T
   y=f[ii]
   wt=np.sqrt(iv[ii]);b=np.linalg.lstsq(B*wt[:,None],y*wt,rcond=None)[0]
   c0=Window(k,x)
   pred=c0.stats(w[j],0)[0]
   assert abs(pred-b[-1])<2e-6,(k,x,pred,b[-1])
   fake=(A@np.exp(-.5*((w-x)/.95)**2))+3+0.01*(w-x)
   d[k+'FLUX']=fake
   (xf,vf,ff),se=fit(k,x,18,1)
   assert abs(xf-x)<.04 and abs(ff-.95*np.sqrt(2*np.pi))<.05,(k,x,xf,vf,ff)
   d[k+'FLUX']=f
print('PASS twelve independent matrix comparisons + twelve line injections')
