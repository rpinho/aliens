from motion import *
def run():
 stars,d,ids=get();p=pm(stars[STAR]);speed=np.linalg.norm(p);u=p/speed
 results=[];positions=[]
 for b in (1,2):
  a=d[STAR,b];t=a[:,0];dr=a[:,3]
  refs=[];ids0=[]
  for k in ids:
   if k==STAR:continue
   sub=d[k,b];arr=[]
   for tt,di in zip(t,dr):
    j=sub[(abs(sub[:,0]-tt)<.15)&(sub[:,3]==di)]
    if len(j)!=1:break
    arr.append(j[0,1:3]-j[0,0]*pm(stars[k]))
   else:
    refs.append(arr);ids0.append(k)
  refs=np.array(refs)
  bias=np.median(refs,axis=0)
  leave=np.array([ref-np.median(np.delete(refs,i,axis=0),axis=0) for i,ref in enumerate(refs)])
  aligned=a[:,1:3]-bias
  inv=np.median(a[:,5])/a[:,5]
  frac0=.5
  for tag,f in [('comoving',np.zeros(len(a))),('steady_ratio',np.full(len(a),frac0)),('star_varies',frac0*inv),('background_varies',1-(1-frac0)*inv)]:
   assert f.min()>=0 and f.max()<=1
   mat=np.column_stack([np.ones(len(t)),dr])
   if np.ptp(f)>1e-8:mat=np.column_stack([mat,f-f.mean()])
   # Allow the projected background position to be arbitrary.
   M=np.eye(len(t))-mat@np.linalg.pinv(mat)
   trend=M@t
   slope=trend/(trend@trend)
   obs=aligned@u
   residual=obs-(1-f)*t*speed
   modeled=obs-M@residual
   ctrl=leave@u
   gap=residual@slope
   cg=ctrl@slope
   errs=np.sqrt(np.mean((M@residual)**2));ce=np.sqrt(np.mean((ctrl@M)**2,axis=-1))
   results.append(dict(band=b,model=tag,n_control=len(refs),f_min=f.min(),f_max=f.max(),gap=gap,abs_slope95=np.quantile(abs(cg),.95),abs_slope_max=max(abs(cg)),ge_slope=(abs(cg)>=abs(gap)).sum(),rms=errs,ctrl95=np.quantile(ce,.95),ge_rms=(ce>=errs).sum()))
   for j in range(len(t)):
    positions.append(dict(band=b,model=tag,year=t[j]+2016,mag=a[j,4],forward=int(dr[j]),projected=obs[j],fitted=modeled[j],residual=obs[j]-modeled[j],f=f[j]))
 dump('blends',results);dump('fitted',positions);return results
if __name__=='__main__':run()
