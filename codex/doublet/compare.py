import numpy as np,csv
from scipy.optimize import least_squares
from scipy.special import ndtr
from scipy.sparse import dia_matrix
from pathlib import Path
folder=Path('../desi') if Path('../desi/epochs.npz').exists() else Path('../../outputs/alien-life/desi')
S=dict(np.load(folder/'coadds.npz'));E=dict(np.load(folder/'epochs.npz'))
W=S['9048Z_WAVELENGTH']; T=S['9048Z_TEMPLATE']
keys=['138140','138267','138141']
C=7847.5;R=3729.875/3727.092
def load(k):
 if k=='all':f,iv,m,r=[S['9048Z_'+v] for v in ['FLUX','IVAR','MASK','RESOLUTION']]
 else:f,iv,m,r=[E[k+'Z'+v] for v in ['FLUX','IVAR','MASK','R']]
 return f,iv,m,dia_matrix((r.astype(float),np.arange(5,-6,-1)),shape=(len(W),len(W))).tocsr()
class Pixels:
 def __init__(self,k,half,deg,temp):
  f,iv,m,r=load(k)
  self.k=k;ok=(abs(W-C)<=half)&np.isfinite(f)&(iv>0)&(m==0)
  sel=(abs(W-C)<half+5); w=W[ok]; self.w=W[sel]; weights=np.sqrt(iv[ok])
  q,_=np.linalg.qr(np.vander((w-C)/half,deg+1)*weights[:,None])
  M=(np.eye(len(w))-q@q.T)*weights
  self.y=M@(f[ok]-int(temp)*(r@T)[ok])
  self.A=M@r[ok,:][:,sel].toarray()/.8
  self.support=[int(np.sum(abs(w-v)<1.6)) for v in (C/R,C,C*R)]
 def line(self,x,v):
  s=x*v/299792.458
  y=self.w-x
  def ramp(z):return z*ndtr(z/s)+s*np.exp(-.5*(z/s)**2)/np.sqrt(2*np.pi)
  a=(ramp(y+.8)-2*ramp(y)+ramp(y-.8))/.8
  return self.A@a
def fit(objs,mode):
 def residual(p):
  x,v=p[:2];res=[]
  for j,s in enumerate(objs):
   l=s.line(x,v)
   if mode!='single':l+=p[-1]*s.line(x*R,v)
   res.extend(s.y-p[j+2]*l)
  return res
 n=len(objs); hi=[C+2,130]+[25]*n;lo=[C-2,0.1]+[0]*n
 if mode!='single':
  hi.append(1.5);lo.append(.35)
  if mode=='red':
   hi[0]=(C+2)/R;lo[0]=(C-2)/R
 starts=([C] if mode!='red' else [C/R])
 ans=[]
 for seed in starts:
  for sig in [3,45,95]:
   p=[seed,sig]+[3]*n+([] if mode=='single' else [1.3 if mode=='red' else .55])
   z=least_squares(residual,p,bounds=(lo,hi),max_nfev=100)
   assert z.success
   ans.append((2*z.cost,*z.x))
 return min(ans)
def measure(objs):
 a,b,c=[fit(objs,t) for t in ['single','blue','red']]
 best=min(b,c)
 return dict(single_chi=a[0],singlet=a[1],width_kms=a[2],blue_chi=b[0],red_chi=c[0],delta=best[0]-a[0],doublet_blue=best[1],doublet_red=best[1]*R,ratio=best[-1],doublet_width=best[2])
def main():
 results=[]
 for h,deg,tmpl in [(18,1,0),(14,1,0),(24,1,0),(18,2,0),(18,1,1)]:
  px=[Pixels(k,h,deg,tmpl) for k in keys]
  groups=[px,[Pixels('all',h,deg,tmpl)]]+([[q] for q in px] if (h,deg,tmpl)==(18,1,0) else [])
  for group in groups:
   row=dict(half=h,degree=deg,template=tmpl,key='joint' if len(group)>1 else group[0].k,**measure(group))
   results.append(row);print(h,deg,tmpl,row['key'],*[round(row[k],3) for k in ('singlet','width_kms','single_chi','blue_chi','red_chi','delta','ratio','doublet_width')],flush=True)
 for p in px:print(p.k,p.support)
 with open('doublet.csv','w') as f:
  w=csv.DictWriter(f,list(results[0]));w.writeheader();w.writerows(results)
if __name__=='__main__':main()
