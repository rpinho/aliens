"""Alternate estimator independent of the line-search scoring code, on the same re-used spectra."""
from measure import raw,h,dump,ts,df,t,mid,offsets
import numpy as np
def alternate():
 fits=[];rows=[];freq={}
 for i in [38,40,42]:
  f=mid[i]+df*np.arange(-3500,3500)
  jj=np.where(abs(f)<=1600)[0]
  peak=f[jj[raw[str(i)][:,jj].argmax(axis=1)]]
  a,b=np.triu_indices(16,k=1)
  drift=np.median((peak[b]-peak[a])/(t[i][b]-t[i][a]))
  center=np.median(peak-drift*t[i])
  hits=abs(peak-(center+drift*t[i]))<3*abs(df)
  freq[i]=center
  fits.append(dict(scan=i,offset=center,slope=drift,n_consistent=hits.sum()))
  for j,v in enumerate(peak):
   rows.append(dict(scan=i,row=j,peak_offset=v,expected=center+drift*t[i][j],matches=hits[j]))
 dump('individual_peaks',rows);dump('robust',fits)
 out=[];combined=[]
 for i in (39,41,43):
  j=38 if i==39 else 40
  y=freq[j]+(freq[j+2]-freq[j])*(ts[i]-ts[j]+t[i])/(ts[j+2]-ts[j])
  bins=3500+np.rint((y-mid[i])/df).astype(int)
  sample=raw[str(i)].astype(float)
  scaled=(sample-np.mean(sample,axis=1,keepdims=True))/np.std(sample,axis=1,keepdims=True)
  ix=bins[:,None,None]+offsets[None,:,None]+np.array([-1,0,1])
  s=scaled[np.arange(16)[:,None,None],ix].sum(axis=(0,2))/np.sqrt(48)
  combined.append(s)
  out.append(dict(scan=i,score=s[0],at_least=(s[1:]>=s[0]).sum(),controls=len(s)-1))
 s=sum(combined)/np.sqrt(len(combined));out.append(dict(scan='pooled',score=s[0],at_least=(s[1:]>=s[0]).sum(),controls=len(s)-1))
 dump('robust_off',out)
 return fits,out
if __name__=='__main__':print(alternate())
