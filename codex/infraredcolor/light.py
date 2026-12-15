from color import dump,read
import numpy as np
from scipy.signal import lombscargle
sectors=[4,31,42,43,44,70,71]
raw=np.load('tess.npz');ids=list(dict.fromkeys(r['id'] for r in read("tess_files")))
def binlc(k,s,b):
 a=raw[f't{k}_{s}'];a=a[(a[:,3]==0)&np.isfinite(a[:,b])&np.isfinite(a[:,0])]
 day=a[:,0];f=a[:,b]/np.median(a[:,b]);sel=np.floor(day*10).astype(int)
 return np.array([(j/10+.05,np.median(f[sel==j])) for j in np.unique(sel)])
def period(t,f):
 om=2*np.pi*np.arange(.1,2.50001,.002)
 z=lombscargle(t-t.mean(),f-f.mean(),om,normalize=True)
 return 2*np.pi/om[np.argmax(z)],z.max()
def summary(s,b,k,x,field):
 t,f=x.T; p,pow=period(t,f)
 align=np.array([np.interp(t,*m.T) for m in field])
 m=np.median(align,axis=0)
 amp=lambda y:100*(np.quantile(y,.95)-np.quantile(y,.05))
 return dict(id=k,sector=s,mode=['PDC','SAP'][b-1],n=len(f),first=t.min(),last=t.max(),range90_pct=amp(f),period=p,power=pow,field_r=np.corrcoef(f,m)[0,1],after_field_pct=amp(f-m))
if __name__=='__main__':
 results=[]
 for b in [1,2]:
  for s in sectors:
   curves=[binlc(k,s,b) for k in ids]
   for i,k in enumerate(ids): results.append(summary(s,b,k,curves[i],[m for j,m in enumerate(curves) if j!=0 and j!=i]))
 dump('sectors',results)
