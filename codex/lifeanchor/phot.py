from common import *
from itertools import product
def read(name):return list(csv.DictReader(open(name)))
r=read('meta.csv')
d=np.load('phot.npz')
assert np.array_equal(sid,d['sid'])
D=d['value']
def col(key,t=float):return np.array([t(q[key])for q in r])
visit=col('visit',int);event=col('event',int).astype(bool);camera=col('camera',str);band=col('band',str)
mid=col('mid');err=col('exposure')/86400
old=visit>100
air=col('air');seeing=col('seeing')
apps=['kron','fixed'];methods=['median','bc']
ref=(mag>10.5)&(mag<13.5)&(abs(bg-bg[0])<.85)
ref[0]=False
matched=(abs(mag-mag[0])<1.5)&(abs(bg-bg[0])<.75);matched[0]=False
parity=(sid.astype(np.int64)//128)%2
good=(D[:,:,3]==0)&(D[:,:,2]<.9*col('saturation')[:,None])&(D[:,:,9]<=1.5)
def raw(app):
 y=D[:,:,int(app=='kron')]/col('exposure')[:,None]
 return np.where(good&(y>0),-np.log(y),np.nan)
def mad(x,axis=0):return 1.4826*np.nanmedian(abs(x-np.nanmedian(x,axis=axis,keepdims=True)),axis=axis)
def summary():
 out=[]
 for v,b in sorted(set(zip(visit,band))):
  k=(visit==v)&(band==b)
  a=D[k,0,:];s=good[k]
  out.append(dict(visit=v,band=b,cam=camera[k][0],n=k.sum(),minutes=np.ptp(mid[k])*1440,wcsfail=np.sum(col('wcs')[k]!=0),quality=s[:,0].sum(),references=np.sum(ref&(s.mean(axis=0)>=.75)),matched=np.sum(matched&(s.mean(axis=0)>=.75)),minFWHM=np.nanmin(seeing[k]),maxFWHM=np.nanmax(seeing[k]),airmin=air[k].min(),airmax=air[k].max(),maxpeak=np.nanmax(a[:,2]/col('saturation')[k]),maxsep=np.nanmax(a[:,9]),noise=np.nanmedian(a[:,5]/a[:,1])))
 write('quality.csv',out)
def linear(Y,mask):
 X=np.column_stack([np.ones(len(sid)),mag-mag[0],bg-bg[0]])
 # Per-exposure Huber IRLS with bounded weights. Vectorize over rows.
 x=X[mask];y=Y[:,mask]
 valid=np.isfinite(y);w=valid.astype(float)
 for _ in range(4):
  A=(x.T[None,:,:]*w[:,None,:])@x
  z=(np.where(valid,y,0)*w)@x
  betas=(np.linalg.pinv(A)@z[:,:,None])[:,:,0]
  resid=y-betas@x.T
  lim=np.maximum(.002,1.5*mad(resid,axis=1))
  w=np.where(valid,np.minimum(1,lim[:,None]/np.maximum(abs(resid),1e-10)),0)
 return betas@X.T
def correct(y,method):
 z=y-np.nanmedian(y,axis=0)
 sel=ref&(np.isfinite(z).mean(axis=0)>=.75)
 out=np.full(y.shape,np.nan)
 for skip in [-1,*np.flatnonzero(sel)]:
  mask=sel.copy()
  if skip>=0:mask[skip]=False
  if sum(mask)<5:continue
  pred=np.nanmedian(z[:,mask],axis=1)[:,None]if method=='median'else linear(z,mask)
  v=z-pred
  v[np.isfinite(z[:,mask]).sum(1)<5]=np.nan
  if skip<0:out[:,~sel]=v[:,~sel]
  else:out[:,skip]=v[:,skip]
 return out
def build(app,method):
 y=raw(app);out=np.full(y.shape,np.nan)
 for v in np.unique(visit[~old]):
  k=visit==v
  out[k]=correct(y[k],method)
 for b in np.unique(band[old]):
  k=old&(band==b)
  out[k]=correct(y[k],method)
 return out
if __name__=='__main__':
 summary()
 for a,m in product(apps,methods):
  v=build(a,m)
  np.savez_compressed(a+'_'+m+'.npz',val=v)
