from flank import *
from itertools import product
def curves(z,p,u,samples=128):
 # Area of obscured disk evaluated in projected planet-centric polar coordinates
 # for a uniformly bright or linearly limb-darkened stellar disk.
 a=np.sqrt((np.arange(samples)+.5)/samples)[:,None]*p
 c=np.cos((np.arange(samples)+.5)*(np.pi/samples))[None,:]
 xx=(a*c).ravel();rr=np.broadcast_to(a**2,(samples,samples)).ravel()
 out=[]
 for q in np.array_split(z,10):
  m=1-q[:,None]**2-2*q[:,None]*xx-rr
  valid=m>0
  area=valid.mean(axis=1)
  mu=np.sqrt(np.maximum(m,0.)).mean(axis=1)
  out.append(p*p*((1-u)*area+u*mu)/(1-u/3))
 return np.concatenate(out)
def gridtest():
 f=fits.getdata('q8.fits')
 assert fits.getheader('q8.fits')['KEPLERID']==8462852
 time=f['TIME']+2454833-t0+3*1035.11
 good=(f['SAP_QUALITY']==0)&(f['PDCSAP_FLUX']>0)&(f['SAP_FLUX']>0)
 k=np.flatnonzero(good&(abs(time)<1))
 q=f['PDCSAP_FLUX'][k].astype(float)
 assert np.all(np.diff(q[(time[k]>=-.6)&(time[k]<.45)])<0)
 c0=time[k][None,:]-shifts[:,None]
 # Full rigid-shape overlay global rise constrained on the candidate flank.
 def fitmeta(pred):
  y=template_tess
  diff=pred-y
  return np.sqrt(np.mean(diff**2)),np.mean(diff)
 z=np.linspace(0,1.15,1201)
 lookup={}
 for p in [.107,.111,.115]:
  a=curves(z,p,0);b=curves(z,p,.9)
  for u in [0,.3,.6,.9]:
   r=u/.9
   lookup[p,u]=((1-r)*a+r*b*(1-.9/3))/(1-u/3)
 tt=np.arange(-.53,.531,.004)
 template_tess=1-np.exp(-tess(tt))
 mask=(time[k]>=-.6)&(time[k]<.45)
 rows=[]
 for b,p,h,u in product([.72,.76,.81],[.107,.111,.115],np.arange(18,25),[0,.3,.6,.9]):
  vel=np.sqrt((1+p)**2-b*b)/(h/48)
  occult=lambda xx:np.interp(np.hypot(xx*vel,b),z,lookup[p,u],right=0)
  pred=occult(tt)
  rms,offset=fitmeta(pred)
  depth=occult(c0[:,:,None]+step*np.linspace(-.5,.5,11)).mean(2)
  bg=q[None,:]/(1-depth)
  a=bg[:,mask]
  # Maximum recovery above any earlier running minimum on this declining interval.
  rise=(a/np.minimum.accumulate(a,axis=1)-1).max(1)
  rows.append(dict(b=b,p=p,h=h,u=u,depth=pred.max(),tessrms=rms,offset=offset,minrise=min(rise),maxrise=max(rise),nominal=rise[34],shift=shifts[np.argmin(rise)]))
 write('physical.csv',rows)
 for g in [rows,[r for r in rows if r['h']==21],[r for r in rows if r['tessrms']<.0015]]:
  if not g:continue
  print(len(g),min(g,key=lambda r:r['minrise']),min(g,key=lambda r:r['tessrms']))
if __name__=='__main__':gridtest()
