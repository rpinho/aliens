import numpy as np,csv
from scipy.optimize import least_squares
from scipy.special import ndtr
c=299792.458
WR=4960.295/5008.239
d=dict(np.load('data.npz'))
class Window:
 def __init__(self,key,x0,half=18,deg=1):
  w,f,iv,m,R=[d[key+s] for s in ['WAVE','FLUX','IVAR','MASK','R']]
  ix=np.flatnonzero((abs(w-x0)<half)&(m==0)&np.isfinite(f)&(iv>0))
  rad=R.shape[0]//2
  assert R.shape[0]==rad*2+1
  ix=ix[(ix>=rad)&(ix<len(w)-rad)]
  if len(ix)<half*1.4:raise ValueError(key)
  self.step=np.median(np.diff(w))
  assert np.allclose(np.diff(w),self.step)
  wt=np.sqrt(iv[ix])
  bas=np.vander((w[ix]-x0)/half,deg+1)*wt[:,None]
  Q,_=np.linalg.qr(bas); H=(np.eye(len(ix))-Q@Q.T)*wt
  self.y=H@f[ix]
  # DESI resolution is stored down columns, with central diagonal at rad.
  diags=np.arange(-rad,rad+1)
  cols=ix[:,None]+diags
  mat=np.zeros((len(ix),cols.max()-cols.min()+1))
  mat[np.arange(len(ix))[:,None],cols-cols.min()]=R[rad-diags,cols]
  self.w=w[cols.min():cols.max()+1]
  self.mat=H@mat/self.step
 def profile(self,x,v):
  # Linear deposition integrated over a Gaussian distribution of line centers.
  if v==0:return self.mat@np.maximum(1-abs(self.w-x)/self.step,0)
  s=x*max(v,.00001)/c
  y=self.w-x
  def ramp(z):return z*ndtr(z/s)+s*np.exp(-.5*(z/s)**2)/np.sqrt(2*np.pi)
  p=(ramp(y+self.step)-2*ramp(y)+ramp(y-self.step))/self.step
  assert abs(sum(p)-1)<.002
  return self.mat@p
 def stats(self,x,v):
  p=self.profile(x,v);se=1/np.linalg.norm(p);zz=p@self.y*se
  return zz*se,se,zz
def fit(key,x0,half,deg):
 w=Window(key,x0,half,deg)
 def resid(a):
  x,v,f=a;return w.y-f*w.profile(x,v)
 res=min([least_squares(resid,[x0,init,3.],bounds=([x0-2,0,0],[x0+2,120,100]),xtol=1.e-10) for init in [1,20,60]],key=lambda a:a.cost)
 return res.x,w.stats(*res.x[:2])[1]
tests=[('18027',8012.,['101890','101891']),('31402',8378.4,['124142','124035'])]
rows=[];ctrl=[]
for h,start,ee in tests:
 for half,deg in [(18,1),(12,1),(24,1),(18,2)]:
  (a,v,f),se=fit(h,start,half,deg)
  x=a*WR;pred=f/2.98
  for e in ([h]+ee if (half,deg)==(18,1) else [h]):
   w=Window(e,x,half,deg)
   g,err,z=w.stats(x,v)
   diff=(g-pred)/np.hypot(err,se/2.98)
   gain=z*z-((g-pred)/err)**2
   near=abs(d[e+"WAVE"]-x)<1.6
   good=int(np.sum(near&(d[e+"MASK"]==0)&(d[e+"IVAR"]>0)))
   rows.append(dict(key=e,usable_core=good,window=half,degree=deg,center=a,redshift=a/5008.239-1,dispersion=v,primary=f,primary_se=se,secondary_x=x,pred=pred,measured=g,error=err,z=z,diff=diff,dchi2=gain))
   print(e,half,deg,*['%.3f'%u for u in [a,v,x,pred,g,err,z,diff,gain]])
  if (half,deg)!=(18,1):continue
  for shift in np.r_[np.arange(-160,-7,4),np.arange(8,161,4)]:
   if abs(x+shift-a)<25:continue
   try:g,err,z=Window(h,x+shift).stats(x+shift,v)
   except ValueError:continue
   ctrl.append(dict(key=h,shift=shift,z=z,gain=z*z-((g-pred)/err)**2))
for name,table in [('fits',rows),('offsets',ctrl)]:
 with open(name+'.csv','w') as fp:
  wr=csv.DictWriter(fp,list(table[0]));wr.writeheader();wr.writerows(table)
for key,_,_ in tests:
 main=next(r for r in rows if r['key']==key)
 tests1=[r for r in ctrl if r['key']==key]
 print(key,'controls',len(tests1),'ge z',sum(r['z']>=main['z'] for r in tests1),'ge gain',sum(r['gain']>=main['dchi2'] for r in tests1))
