from gaps import *
import itertools
x,y,e=np.loadtxt('B1.csv',skiprows=1,delimiter=',').T
def binning(x,y,e):
 d=np.floor(x).astype(int);out=[]
 for day in np.unique(d):
  v=d==day
  w=1/e[v]**2
  out.append([np.average(x[v],weights=w),np.average(y[v],weights=w),1/np.sqrt(w.sum())])
 return np.array(out).T
def kepler(phase,ecc,omega):
 nu=np.pi/2-omega
 E0=np.arctan2(np.sqrt(1-ecc**2)*np.sin(nu),ecc+np.cos(nu))
 M=E0-ecc*np.sin(E0)+phase*2*np.pi
 E=M.copy()
 for i in range(8):E-=(E-ecc*np.sin(E)-M)/(1-ecc*np.cos(E))
 true=np.arctan2(np.sqrt(1-ecc**2)*np.sin(E),np.cos(E)-ecc)
 return np.cos(true+omega)+ecc*np.cos(omega)
def fit(data,p,jitter,two=False,ecc=0,omega=0,sgn=1):
 xt,y,sig=data
 weight=1/np.sqrt(sig**2+jitter**2)
 phase=(xt-(T0-2457000))/p
 F=sgn*kepler(phase,ecc,omega)
 if ecc==0:assert np.allclose(F,-sgn*np.sin(phase*2*np.pi))
 Z=np.ones((len(y),1))
 if two:Z=np.column_stack([Z,xt<1700])
 def residue(v):
  X=Z*weight[:,None]
  return v*weight-X@np.linalg.lstsq(X,v*weight,rcond=None)[0]
 vr=residue(y);u=residue(F);amp=max(0,min(500,(u@vr)/(u@u)))
 return amp,np.sum((vr-amp*u)**2),np.sum(vr**2),np.sqrt(1/(u@u))
def run():
 d=binning(x,y,e);raw=np.stack([x,y,e])
 print('observations',len(x),'days',d.shape[1])
 probes=[(f'W{i+1}',(l+r)/2)for i,(l,r)in enumerate(P)]+[(f'G{i+1:02d}',(l+r)/2)for i,(l,r)in enumerate(intervals(physical))]
 z=[]
 for label,p in probes:
  for ix,a in enumerate([d,raw]):
   for noise,two in itertools.product([0,100,215,300],[False,True]):
    amp,best,flat,se=fit(a,p,noise,two)
    z.append(dict(label=label,P=p,raw=ix,jitter=noise,two=int(two),K=amp,unc=se,chi=best,improvement=flat-best,wrongSign=flat-fit(a,p,noise,two,sgn=-1)[1]))
    if ix==0 and noise==215 and not two:
     print(label,round(p,4),'K',round(amp,2),'unc',round(se,2),'cost',round(best,4),'delta',round(flat-best,4))
 write('velocities.csv',z)
 check=[]
 for label,p in probes:
  for ecc in [0,.09,.2]:
   fits=[fit(d,p,215,False,ecc,omega) for omega in np.arange(36)*np.pi/18]
   best=min(fits,key=lambda r:r[1])
   hold=[fit(np.delete(d,j,axis=1),p,215,False,ecc,np.argmin([r[1]for r in fits])*np.pi/18)for j in range(d.shape[1])]
   delta=[f[2]-f[1]for f in hold]
   check.append(dict(label=label,P=p,ecc=ecc,K=best[0],chi=best[1],improvement=best[2]-best[1],minLOO=min(delta),maxLOO=max(delta)))
 write('orbit.csv',check)
if __name__=='__main__':run()
