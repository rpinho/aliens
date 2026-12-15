from common import *
from scipy.signal import fftconvolve
from scipy.ndimage import maximum_filter
def read(i):return fits.getdata(Path('../data')/f'{i}.sci',ext=1)
def corr(q,rad,thick=15):
 # 3 pixel bins, annular template minus smooth background
 n=len(q)//3
 z=np.clip(q,0,700).reshape(n,3,n,3).mean((1,3))
 u,v=np.mgrid[-50:51,-50:51]*3
 r=np.hypot(u,v)
 a=(abs(r-rad)<thick).astype(float)
 b=((r<rad+thick*2)&(r>rad-2*thick)&(a==0)).astype(float)
 f=fftconvolve(z,(a/a.sum()-b/b.sum()).astype('f4'),mode='same')
 f[:50]=f[-50:]=0;f[:,:50]=f[:,-50:]=0
 y,x=np.where((f==maximum_filter(f,15))&(f>0))
 order=np.argsort(-f[y,x])
 return np.column_stack([3*x[order]+1,3*y[order]+1,f[y[order],x[order]]])
if __name__=='__main__':
 q=read(82174802)
 for rad in [50,60,70,80,90,100,110,120]:
  a=corr(q,rad)
  print(rad,a[:3].astype(int).ravel(),np.sum(a[:,2]>3))
