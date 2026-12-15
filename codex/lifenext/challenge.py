from pixel import *
def repeat(ap):
 # Exploratory recalibration, withholding BOTH the target and one field star at a time.
 f=np.load('ccd.npz')
 phot=np.array([f[r['id']][:,ap] if r['id'] in f else np.full(len(g),np.nan) for r in R])
 y=-np.log(phot/col('exposure')[:,None])
 checks={};diffs=[];expected=[];ratios=[];matches=[]
 calc(ap,checks)
 obs=[]
 for c,b in itertools.product(['kb55','kb81'],['gp','rp']):
  mode=(cam==c)&(band==b)&np.isfinite(y[:,0])
  out=mode&base
  blocks=[h[mode[h]] for h in groups if day[h[0]]=='2019-09-03' and mode[h].any()]
  assert len(blocks)==2 and all(len(h)==4 for h in blocks)
  change,keep,dp,ok,refs=checks[(c,b,'2019-09-03')]
  # Force all eight imaging exposures per star. Compare with the original looser criteria too.
  ok=ok&np.isfinite(y[np.concatenate(blocks)]).all(axis=0)&(mag<13.5)
  vals=np.full(len(g),np.nan)
  for j in np.flatnonzero(ok):
   q=np.mean(np.isfinite(y[out]),axis=0)>.7
   sel=q&(mag>10.5)&(mag<13.5)&(abs(bg-bg[0])<.85)
   sel[[0,j]]=False
   zp=y-np.nanmedian(y[out],axis=0)
   temp=zp-np.nanmedian(zp[:,sel],axis=1)[:,None]
   noise=mad(temp[out])
   rs=np.argsort(np.where(sel,noise,np.inf))[:min(sel.sum(),15)]
   assert j not in rs and 0 not in rs and len(rs)>=4
   yy=zp[:,j]-np.nanmedian(zp[:,rs],axis=1)
   vals[j]=np.diff([np.median(yy[h]) for h in blocks])[0]
  assert np.isclose(vals[0],change[0])
  diffs.append(vals);expected.append(dp);matches.append(keep)
  ix=np.concatenate(blocks); sky=np.array([f[R[j]['id']][0,2] for j in ix])
  flux=phot[ix,0]
  # approximate Poisson plus read noise. No scintillation, sky-fit uncertainty or comparison noise.
  area=np.pi*((7,10)[ap]**2)
  err=np.sqrt(flux+area*(sky+14.5**2))/flux
  obs.append(dict(radius=(7,10)[ap],camera=c,band=b,delta=vals[0],expected=dp,reference_color=np.median(bg[refs]),target_color=bg[0],exposure_noise=np.median(err),peak_fraction=np.max(col('peak')[ix]/col('saturation')[ix]),worst_separation=np.max(col('separation')[ix]),mean_sky=np.mean(sky)))
 Y=np.array(diffs).T;W=np.array(expected);complete=np.isfinite(Y).all(axis=1)
 keep=np.all(matches,axis=0)
 rmse=np.sqrt(np.mean((Y-W)**2,axis=1))
 aligned=(np.sign(Y)==np.sign(W)).all(axis=1)
 gain=Y@W/(W@W)
 assert aligned[0]
 vals=[]
 for j in np.flatnonzero(complete):
  vals.append(dict(radius=(7,10)[ap],source=g[j]['source_id'],G=mag[j],bp_rp=bg[j],base_heldout=int(keep[j]),matched=int(abs(mag[j]-mag[0])<1 and abs(bg[j]-bg[0])<.5),d55g=Y[j,0],d55r=Y[j,1],d81g=Y[j,2],d81r=Y[j,3],aligned=int(aligned[j]),RMS=rmse[j],gain=gain[j]))
 for mode,mask in [('all',complete),('common',complete&keep),('near',complete&(abs(mag-mag[0])<1)&(abs(bg-bg[0])<.5))]:
  ii=np.flatnonzero(mask&(np.arange(len(g))!=0))
  print((7,10)[ap],mode,len(ii),'field matches signs',aligned[ii].sum(),'field closer',sum(rmse[ii]<=rmse[0]),'target RMS',round(rmse[0],6),'scale',round(gain[0],4),'field scale >= target',sum(gain[ii]>=gain[0]))
 return vals,obs
if __name__=='__main__':
 both=[repeat(i)for i in [0,1]]
 for j,fn in enumerate(['joint','diag']):write(fn+'.csv',sum([r[j]for r in both],[]))
