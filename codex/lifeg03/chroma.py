from shape import *
def mask_shifts():
 result=[]
 for c,b in product(['kb27','kb29'],['rp','B']):
  j=np.flatnonzero(event&(cam==c)&(band==b))
  z=j[np.argsort(abs(time[j]))[:2]]
  y=data_for(np.isin(np.arange(len(cam)),z),7)
  assert (np.flatnonzero(np.isin(np.arange(len(cam)),z))==z).all()
  dif=y[0]-y[1]
  p=A[z,:,2].max(0)
  for cut in [.9,.75,.6,.45,.3]:
   sel=ref&np.isfinite(dif)&(p<cut)
   m=dif.copy();m[~sel]=np.nan;m[0]=dif[0]
   r=detrend(m,'color')
   result.append(dict(cam=c,band=b,cut=cut,allowed=int(p[0]<cut),n=sum(sel),n_bright=sum(sel&(mag<mag[0])),raw=dif[0],median=dif[0]-np.nanmedian(m[sel]),color=r[0]))
 write('chroma.csv',result)
if __name__=='__main__':mask_shifts()
