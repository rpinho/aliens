"""Fit an unresolved line, compare template and field controls. No optimized centers in primary tests."""
import csv,numpy as np
from scipy.sparse import dia_matrix
from pathlib import Path
D=np.load('coadds.npz')
rows=list(csv.DictReader(open('targets.csv')))
def writer(fn,rows):
 with open(fn,'w') as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');wr.writeheader();wr.writerows(rows)
def matrix(R):
 k=len(R)//2
 return dia_matrix((R.astype(float),np.arange(k,-k-1,-1)),shape=(R.shape[-1],)*2).tocsr()
class Spec:
 def __init__(self,w,f,v,m,r,temp):
  self.w=w;self.f=f.astype(float);self.v=np.where((m==0)&(v>0)&np.isfinite(f),v,0.)
  self.R=matrix(r);self.t=self.R@temp
 def profile(self,c):
  j=np.searchsorted(self.w,c)-1
  if j<0 or j>=len(self.w)-1:raise ValueError(c)
  t=(c-self.w[j])/(self.w[j+1]-self.w[j])
  a=np.zeros(len(self.w));a[j:j+2]=[1-t,t]
  return self.R@a/.8
 def line(self,c,subtract=True,span=20.01,extra=None):
  ok=(abs(self.w-c)<span)&(self.v>0)
  x=self.w[ok]-c;p=self.profile(c)[ok]
  basis=[x*0+1,x,p]
  if extra is not None:basis.append(self.profile(extra)[ok])
  y=self.f[ok]-(self.t[ok] if subtract else 0.)
  A=np.array(basis);W=A*self.v[ok]
  try:
   C=np.linalg.inv(W@A.T)
   b=C@(W@y);se=np.sqrt(np.diag(C))
   z=b[2]/se[2]
   return float(b[2]),float(se[2]),float(z),float(np.sum(self.v[ok]*(y-b@A)**2)),len(y)-len(basis)
  except np.linalg.LinAlgError:return (np.nan,)*5
def coadd(hp,b):
 return Spec(*(D[hp+b+'_'+k] for k in ['WAVELENGTH','FLUX','IVAR','MASK','RESOLUTION','TEMPLATE']))
def fields(r):
 e=r['exp'];h=r['hp']+r['cam'].upper()
 get=lambda k:D[e+k]
 w=get('WAVE');t=np.interp(w,D[h+'_WAVELENGTH'],D[h+'_TEMPLATE'])
 mats=[get(k) for k in ['FLUX','IVAR','MASK','R']]
 fibers=get('FIBER')
 for j in range(len(fibers)):
  yield Spec(w,*(a[j] for a in mats),t)
def stats(x,l):
 a,e,z,c2,df=x.line(l)
 step=np.linspace(-2,2,81);zs=np.array([x.line(l+s)[2] for s in step])
 return dict(snr_linear=x.line(l,False)[2],snr_rr=z,flux=a,err=e,chi2=c2,df=df,best=l+step[np.argmax(zs)],peak=zs.max())
def run():
 global D;D=np.load("../pack.npz")
 vals=[];control=[];seen=set()
 for r in rows:
  e=r['exp'];l=float(r['line']);hp=r['hp'];b=r['cam'].upper()
  if hp not in seen:
   seen.add(hp);x=coadd(hp,b)
   vals.append(dict(line=l,obs='combined',**stats(x,l)))
  fibers=D[e+'FIBER'];i,=np.where(fibers==int(r['fiber']))[0]
  sky=D[e+'SKY'];w=D[e+'WAVE'];y=np.argmin(abs(w-l))
  xs=list(fields(r));s=xs[i];vals.append(dict(line=l,obs=e,**stats(s,l)))
  z=np.array([x.line(l,False)[2] for x in xs])
  keep=np.isfinite(z)&(fibers!=fibers[i])
  sk=(D[e+'OBJTYPE']=='SKY')&keep
  local=np.array([s.line(l+.8*j)[2] for j in range(-100,101) if abs(j)>25])
  neighbors=z[(abs(fibers-fibers[i])<=2)&keep]
  control.append(dict(line=l,exp=e,n_ctrl=sum(keep),med=np.median(z[keep]),n_hi=sum(z[keep]>4),max_other=max(z[keep]),sky_n=sum(sk),sky_med=np.median(z[sk]),sky_max=max(z[sk]),adjacent_max=max(neighbors,default=np.nan),sky_ratio=sky[y]/np.median(sky),sky_percentile=np.mean(sky<=sky[y]),local_max=np.nanmax(local),local_n_gt=sum(local>s.line(l)[2])))
 writer('line_stats.csv',vals);writer('control.csv',control)
if __name__=='__main__':run()
