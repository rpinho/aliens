from audit import *
def direct():
 u=late;rows=np.arange(16)[None,:,None];tr=K[0,u,:,None];i=u[:,None,None]
 q=template(np.r_[12,13],0)
 b=m.ap(z[u],k[0,u]*m.df)
 g=transfer(u,q,3)
 shifts=m.shifts[1:]
 # Add in native units, exactly once per spectral cell, without approximating channel shifts.
 vals=y[i[:,:,:,None],rows[:,:,:,None],tr[:,:,:,None]+shifts[None,None,:,None]+np.arange(-3,4)]
 for amp in [0,.25,.5,1,2]:
  injected=vals+amp*med[u,:,None,None]*q
  assert np.all(injected>0)
  raw=((injected-med[u,:,None,None])/sig[u,:,None,None])[:,:,:,2:5].sum((1,3))
  assert np.allclose(raw,b[:,1:]+amp*g[:,None],atol=1e-9)
  controls=b[:,1:]
  center=np.median(controls,axis=1)
  c=controls.sum(0)
  hit=(raw.sum(0)>np.median(c)+4*1.4826022185*np.median(abs(c-np.median(c))))&((raw>center[:,None]).sum(0)>=3)&(raw.sum(0)>np.sort(c)[-16])
  assert np.array_equal(hit,stats(b,amp*g)[1][1:])
  print('direct',amp,hit.sum())
 # Recompute median and MAD after in-place planting to challenge frozen calibration
 rng=np.random.default_rng(38082)
 for amp in [.25,.5,1]:
  changed=0;worst=0
  for ix in np.r_[0,rng.integers(1,len(m.shifts),size=12)]:
   d=m.shifts[ix]
   copy=y[u].copy()
   copy[np.arange(4)[:,None,None],rows,tr+d+np.arange(-3,4)]+=amp*med[u,:,None]*q
   z2=m.standard(copy)
   full=m.ap(z2,(k[0,u]+d)*m.df,d=np.r_[0,m.shifts[1:]-d])
   if ix:full[:,ix]=m.ap(z[u],k[0,u]*m.df,d=np.array([d]))[:,0]
   # Compare to the fixed control population, unchanged spectral cells
   a=m.stats(full)
   sc,pass0=stats(b,amp*g)
   changed+=int(a[3]!=pass0[ix]);worst=max(worst,abs(a[0]-sc[ix]))
  print('renormalize 13 rows of trials',amp,changed,round(worst,5))
def control(seed):
 rng=np.random.default_rng(seed);u=late
 d=rng.integers(-6016,6017,(4096,1,1))
 i=u[None,:,None];j=np.arange(16)[None,None,:]
 q=template(np.r_[12,13],0)
 v=K[0,u][None,:,:]+d
 pop=m.ap(z[u],k[0,u]*m.df)
 counts=[]
 for order in [v,np.roll(v,8,axis=2),rng.permuted(v,axis=2)]:
  den=sig[u][None,:,:]
  a=sum(z[i,j,order+f] for f in [-1,0,1]).sum(2).T
  delta=np.zeros_like(v,dtype=float)
  for f in [-1,0,1]:
   off=order+f-v
   delta+=np.where(abs(off)<=3,q[np.clip(off+3,0,6)],0)
  delta*=med[u][None,:,:]/den
  # Independent judgement through the population controls
  controls=pop[:,1:];c=controls.sum(0)
  for v0 in [a,a+delta.sum(2).T]:
   hit=(v0.sum(0)>np.median(c)+4*1.4826022185*np.median(abs(c-np.median(c))))&((v0>np.median(controls,1)[:,None]).sum(0)>=3)&(v0.sum(0)>np.sort(c)[-16])
   counts.append(int(hit.sum()))
  if order is not v and len(counts)==4:assert np.all(delta==0)
 print(seed,'matched half rolled shuffled, before and after',counts)
 assert counts[1]>4000 and counts[0]<100 and counts[2]==counts[3] and counts[3]<100
def uncertainty():
 src=np.r_[12,13]
 for u in [late,np.r_[14,16],np.r_[15,17]]:
  b=m.ap(z[u],k[0,u]*m.df)
  print('scans',u+27,'actual',round(m.stats(b)[0],5))
  for h0 in [src[:1],src[1:],src]:
   q=template(h0,0);g=transfer(u,q,3)
   print('copied',h0+27,'sum percent',round(q[2:5].sum()*100,4),'passes',stats(b,g)[1][1:].sum())
 row=y[src[:,None,None],np.arange(16)[None,:,None],K[0,src,:,None]+np.arange(-131,132)]
 side=np.r_[-128:-31,32:129]
 a=(row[:,:,130:133]-row[:,:,131+side[:,None]+np.arange(-1,2)].mean(axis=2)).sum(2)/med[src]
 assert np.isclose(a.mean(),template(src,0)[2:5].sum())
 blocks=a.reshape(2,4,4).mean(-1)
 rng=np.random.default_rng(3938)
 f=blocks[np.arange(2)[None,:,None],rng.integers(0,4,(4096,2,4))].mean((1,2))
 b=m.ap(z[late],k[0,late]*m.df)
 s=np.array([stats(b,(med[late]/sig[late]).sum(1)*t)[1][1:].sum() for t in np.percentile(f,[0,2.5,50,97.5,100])])
 print('block resampling min 2.5 50 97.5 max percent & passes',np.round(100*np.percentile(f,[0,2.5,50,97.5,100]),3),s)
def near():
 shifts=np.arange(-23,24)[:,None]*257+np.arange(-128,129)
 assert np.unique(shifts).size==shifts.size
 for u in [late]+[np.array([i])for i in late]:
  b=m.ap(z[u],k[0,u]*m.df);base=b[:,1:].sum(0)
  delta=m.ap(z[u],k[0,u]*m.df,d=shifts.ravel()).sum(0).reshape(shifts.shape)
  sc=(delta-np.median(base))/(1.4826022185*np.median(abs(base-np.median(base))))
  pk=np.argmax(sc[23])
  print('exploratory',u+27,'peak channel offset, score, as strong of 46',pk-128,round(sc[23,pk],4),int((sc.max(1)>=sc[23,pk]).sum()-1))
if __name__=='__main__':
 direct();control(997);control(252);uncertainty();near()
