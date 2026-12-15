import sys
LOCAL='--local'in sys.argv
from raw import *
Y,X=np.mgrid[-5:6,-5:6];R=X*X+Y*Y
sample=R<=16
x=X[sample];y=Y[sample]
def coords(patches):
 im=patches.astype(float)
 ring=im[:,R>=20]
 mask=np.isfinite(im[:,sample])
 ok=(mask.sum(1)>=39)&np.isfinite(im[:,4:7,4:7]).all((1,2))&(np.isfinite(ring).sum(1)>=20)
 ix=np.flatnonzero(ok)
 sky=np.nanmedian(ring[ix],axis=1)
 noise=np.nanmedian(abs(ring[ix]-sky[:,None]),axis=1)*1.4826
 peak=im[ix][:,R<=2].max(1)-sky
 snr=peak/np.maximum(noise,1.e-7)
 select=(noise>0)&(snr>=20);ix=ix[select]
 snr=snr[select];peak=peak[select];sky=sky[select]
 z=(im[ix][:,sample]-sky[:,None])/peak[:,None]
 valid=mask[ix];z[~valid]=0
 q=np.zeros(len(z));u=q.copy()
 for _ in range(20):
  w=z*np.exp(-((x-q[:,None])**2+(y-u[:,None])**2)/(2*1.15**2))
  den=np.maximum(w.sum(1),1.e-7)
  q=np.clip((w@x)/den,-3,3);u=np.clip((w@y)/den,-3,3)
 mom=np.column_stack([q,u])
 par=np.tile([1.,0.,0.,1.,0.],(len(z),1))
 for _ in range(12):
  a,q,u,s,c=par.T[:,:,None]
  dx=x-q;dy=y-u;r2=dx*dx+dy*dy;v=np.exp(-.5*r2/(s*s));f=a*v;h=f/(s*s)
  J=np.stack([v,h*dx,h*dy,h*r2/s,np.ones_like(v)],-1)*valid[...,None];jt=J.swapaxes(1,2)
  dp=np.linalg.solve(jt@J+np.eye(5)*1.e-9,jt@(z-f-c)[...,None])[...,0]
  par+=np.clip(dp,-.55,.55);par[:,3]=np.clip(par[:,3],.35,2.5)
 gauss=par[:,1:3]
 good=(np.linalg.norm(gauss,axis=1)<=1.5)&(np.linalg.norm(mom,axis=1)<=1.5)&(par[:,3]>=.65)&(par[:,3]<=1.85)&(par[:,0]>0)
 return ix[good],np.stack([gauss,mom],axis=1)[good],np.column_stack([snr,sky,peak,par])[good]
def weights(v):
 # Keys cubic interpolation, convolution coefficients at sample locations −1..2.
 z=np.abs(np.arange(-1,3)[None,:]-v[:,None])
 return np.where(z<=1,1-2.5*z**2+1.5*z**3,np.where(z<2,2-4*z+2.5*z**2-.5*z**3,0))
def shift(a,u,v):
 # Shift the actual empirical cutout by (u,v) with zero background outside.
 m=len(a);center=np.arange(11)[None,:]
 ix=np.arange(m)[:,None,None];yy=center[None,0,:,None];xx=center[None,0,None,:]
 offx=np.floor(-u).astype(int);offy=np.floor(-v).astype(int)
 xw=weights(-u-offx);yw=weights(-v-offy)
 padded=np.pad(a,((0,0),(4,4),(4,4)))
 z=np.zeros((m,19,11))
 for j in range(4):
  z+=padded[ix,np.arange(19)[None,:,None],xx+offx[:,None,None]+j+3]*xw[:,j,None,None]
 out=np.zeros_like(a)
 for j in range(4):
  out+=z[ix,yy+offy[:,None,None]+j+3,xx]*yw[:,j,None,None]
 return out
def check():
 rng=np.random.default_rng(10789);z=rng.normal(size=(100,11,11))
 assert np.max(abs(z-shift(z,np.zeros(100),np.zeros(100))))<1e-12
 assert np.max(abs(z[:,:-1,1:]-shift(z,-np.ones(100),np.ones(100))[:,1:,:-1]))<1e-12
def fourier(a,u,v):
 m=len(a);n=24
 x=np.fft.rfftfreq(n);y=np.fft.fftfreq(n)
 phase=np.exp(-2j*np.pi*(x[None,None,:]*u[:,None,None]+y[None,:,None]*v[:,None,None]))
 z=np.fft.rfft2(a,s=(n,n),axes=(1,2))
 return np.fft.irfft2(z*phase,s=(n,n),axes=(1,2))[:,:11,:11]
frame=read('localframes.csv'if LOCAL else 'frames.csv')
images=np.load('local.npz'if LOCAL else 'patch.npz')
data=images['data'];im=images['im'];J=data[:,6:10].reshape(-1,2,2)
fi,ga=data[:,:2].astype(int).T
band=np.array([frame[k]['band']for k in fi])
time=np.array([(float(frame[k]['mjd'])-57388.5)/365.25 for k in fi])
sep=.469600-speed*time
def select(b):
 sel=np.flatnonzero(band==b);best={}
 for i in sel:
  if ga[i]not in best or data[i,-1]>data[best[ga[i]],-1]:best[ga[i]]=i
 return np.array(list(best.values()),int)
def measure(inds):
 rows=im[inds]
 complete=np.isfinite(rows).all((1,2))
 return coords(np.where(complete[:,None,None],rows,np.nan))
if __name__=='__main__':
 from collections import Counter
 for b in np.unique(band):
  ix=select(b);ii=ix[ids[ga[ix]]!=ID];j,c,p=measure(ii)
  print(b,len(ix),len(j),np.quantile(p[:,0],[.2,.5,.8])if len(p)else'', 'bright',np.sum(p[:,0]>=40),Counter(fi[ii[j]]))
