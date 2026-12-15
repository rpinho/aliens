from color import *
def calc(ap,collect=None):
 f=np.load('ccd.npz')
 phot=np.full((len(R),len(g)),np.nan)
 for j,r in enumerate(R):
  if r['id']in f:phot[j]=f[r['id']][:,ap]
 y=-np.log(phot/col('exposure')[:,None])
 vals=[];diffs=[]
 for c,b in itertools.product(['kb55','kb81'],['gp','rp']):
  mask=(cam==c)&(band==b)&np.isfinite(y[:,0])
  out=mask&base
  use=np.mean(np.isfinite(y[out]),axis=0)>.7
  sel=use&(mag>10.5)&(mag<13.5)&(abs(bg-bg[0])<.85)
  sel[0]=False
  zp=y-np.nanmedian(y[out],axis=0)
  temp=zp-np.nanmedian(zp[:,sel],axis=1)[:,None]
  noise=mad(temp[out])
  refs=np.argsort(np.where(sel,noise,np.inf))[:min(sel.sum(),15)]
  assert len(refs)>=4 and 0 not in refs
  zp-=np.nanmedian(zp[:,refs],axis=1)[:,None]
  frames=defaultdict(list)
  for h in groups:
   h=h[mask[h]]
   if not len(h):continue
   val=np.nanmedian(zp[h],axis=0)
   frames[day[h[0]]].append((np.mean(t[h]),val,np.mean(estimate(t[h]))))
   vals.append(dict(aperture=(7,10)[ap],camera=c,band=b,date=day[h[0]],time=np.mean(t[h]),count=len(h),references=len(refs),depth=1-np.exp(-val[0]),pdc=np.mean(estimate(t[h])),noise=mad(zp[h,0])))
  for k,blocks in frames.items():
   if len(blocks)!=2:continue
   a,z=blocks
   d=z[1]-a[1]
   keep=use&np.isfinite(d)&(mag<13.5)
   keep[refs]=False;keep[0]=False
   if collect is not None:collect[(c,b,k)]=(d,keep,z[2]-a[2],use,refs)
   diffs.append(dict(aperture=(7,10)[ap],camera=c,band=b,date=k,change=d[0],pdc=z[2]-a[2],reference_count=len(refs),heldout=keep.sum(),heldout_median=np.nanmedian(d[keep]),heldout_mad=mad(d[keep]),heldout_ge=sum(np.abs(d[keep])>=abs(d[0]))))
 return vals,diffs
if __name__=='__main__':
 res=[calc(i)for i in [0,1]]
 for i,name in enumerate(['pixel_groups','pixel_changes']):write(name+'.csv',sum([r[i] for r in res],[]))
