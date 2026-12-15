from obs import *
import numpy as np
from scipy.ndimage import gaussian_filter
def peaks(img):
 s=gaussian_filter(np.nan_to_num(img),2.5)
 s[:40]=0;s[-40:]=0;s[:,:40]=0;s[:,-40:]=0
 out=[]
 for _ in range(6):
  y,x=np.unravel_index(abs(s).argmax(),s.shape)
  out.append((int(x),int(y),round(float(s[y,x]),4)));s[y-40:y+41,x-40:x+41]=0
 return out
if __name__=='__main__':
 for k in ['standard','manifest']:
  g=manifest(k)
  for i in range(0,6 if k=='standard' else 2,2):
   a,b=map(load,g[i:i+2])
   p,q,r=[h.data.astype(float)for h in a[1:]]
   print(i,np.nanmedian(p),np.nanmedian(q),np.nanmedian(r),np.nanstd(r),np.nanstd(r-(p-q)),np.nanstd(r+(p-q)),np.nanstd((p-q)/2-r),np.nanstd((p-q)/2+r),np.isfinite(r).mean())
   if k=='standard':print(peaks(r-b[3].data))
