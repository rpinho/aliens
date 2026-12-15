from times import *
import itertools
from collections import defaultdict
import warnings
warnings.simplefilter('ignore',RuntimeWarning)
R=list(csv.DictReader(open('meta.csv')))
def col(k,typ=float):return np.array([typ(r[k])for r in R])
q=np.load('LCO.npz');v=q['data']; g=stars()[2];assert np.array_equal(stars()[1],q['ids'])
t=col('BJD')-T0
day=np.array([r['date'][:10]for r in R]);cam=col('camera',str);band=col('band',str)
air=col('airmass');seeing=col('seeing')
base=abs(t)>.6
bg=np.array([float(r['bp_rp']or np.nan)for r in g])
mag=np.array([float(r['phot_g_mean_mag'])for r in g])
valid=(v[:,:,6]==0)&(v[:,:,7] <col('saturation')[:,None]*.90)&(col('wcs')[:,None]==0)&(v[:,:,0]>0)&(col('bad')[:,None]<=0)
# Full-frame quality flags at the target are applied to the entire observation, including comparisons.
methods=['linear','flat']
def write(path,rows):
 with open(path,'w')as f:
  w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:(f'{a:.8g}'if isinstance(a,(np.floating,float))else a)for k,a in r.items()})
def mad(a,axis=0):
 return np.nanmedian(abs(a-np.nanmedian(a,axis=axis,keepdims=True)),axis=axis)*1.4826
def regress(y,ix,x,mode):
 b=ix&base&np.isfinite(y)&np.isfinite(x).all(1)
 if len(set(day[b]))<3 or b.sum()<7:return np.full_like(y,np.nan)
 if mode=='flat':return y-np.nanmedian(y[b])
 b0=b.copy()
 for _ in range(3):
  coeff=np.linalg.lstsq(x[b],y[b],rcond=None)[0]
  dy=y-x@coeff
  use=b0&(abs(dy)<max(3.5*mad(dy[b]),.005))
  if use.sum()<7:break
  b=use
 return dy
def phot(ap,mode):
 flux=np.where(valid,v[:,:,ap],np.nan)
 y=-np.log(flux/col('exposure')[:,None])
 result=np.full_like(y,np.nan)
 refcount=np.zeros(len(y))
 refs=set()
 for c,b in itertools.product(['kb55','kb81'],['gp','rp']):
  ix=(cam==c)&(band==b)
  mask=ix&base
  frac=np.mean(np.isfinite(y[mask]),axis=0)
  ref=(frac>=.70)&(mag>10.5)&(mag<13.5)&(abs(bg-bg[0])<.85)
  ref[0]=False
  t0=y-np.nanmedian(y[mask],axis=0)
  rough=np.nanmedian(t0[:,ref],axis=1)
  noise=mad((t0-rough[:,None])[mask])
  ref&=noise<.03
  if ref.sum()<5:raise ValueError((c,b,ref.sum()))
  # Rank by stability in out-of-transit observations; lock reference set for the whole camera and filter.
  rr=np.argsort(np.where(ref,noise,np.inf))[:min(ref.sum(),15)]
  refs.update(rr)
  refcount[ix]=len(rr)
  weight=1/(noise[rr]**2+.003**2)
  u=t0[:,rr]
  spread=abs(u-np.nanmedian(u,axis=1)[:,None])
  keep=np.isfinite(u)&(spread<.045)
  zp=np.nansum(np.where(keep,u,np.nan)*weight,axis=1)/(keep@weight)
  zp[keep.sum(1)<max(4,len(rr)*.60)]=np.nan
  x=np.stack([np.ones(len(y)),air-1.25,seeing-2.5],axis=1)
  for k in np.where((frac>=.70)&(mag<14.5))[0]:
   tmp=regress(t0[:,k]-zp,ix,x,mode)
   result[ix,k]=1-np.exp(-tmp[ix])
 return result,refs,refcount
def group():
 out={}
 for i in np.argsort(t):
  k=(cam[i],day[i])
  u=out.setdefault(k,[[]])
  if u[-1] and t[i]-t[u[-1][-1]]>20/1440:u.append([])
  u[-1].append(i)
 return [np.array(h)for v in out.values()for h in v]
groups=group()
def summary(ap,mode):
 result,refs,n=phot(ap,mode)
 pdc=estimate(t);sap=estimate(t,'sap')
 vals=[];gr=[]
 for gid,h in enumerate(groups):
  for b in ['gp','rp']:
   u=h[band[h]==b]
   if not len(u):continue
   data=result[u]; vv=np.nanmedian(data,axis=0)
   vals.append(dict(group=gid,camera=cam[u[0]],date=day[u[0]],band=b,dt=np.mean(t[u]),n=len(u),valid=np.isfinite(data[:,0]).sum(),nrefs=n[u[0]],air=np.mean(air[u]),seeing=np.mean(seeing[u]),target=vv[0],scatter=mad(data[:,0]),shape=np.mean(transit(t[u])),pdc=np.mean(pdc[u]),sap=np.mean(sap[u])))
   gr.append(vv)
 return vals,np.array(gr),refs
if __name__=='__main__':
 print('N, cameras',len(R),[(c,sum(cam==c))for c in sorted(set(cam))])
 print('Event frames',sum(~base),'good',valid[~base,0].sum())
 out={}
 for ap,mode in itertools.product(range(3),methods):
  tag=str(ap)+mode
  vals,m,refs=summary(ap,mode)
  write('groups'+tag+'.csv',vals)
  out[tag]=m;out[tag+'refs']=sorted(refs)
 np.savez_compressed('controls.npz',**out)
