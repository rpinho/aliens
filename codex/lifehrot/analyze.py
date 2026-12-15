from design import *
def series(src,t,y,k,period,seed=13,season=None,full=True):
 rng=np.random.default_rng(seed+len(t))
 s=years(t)if season is None else season
 model=project(t,k,s)
 H,W,clean,Z,X,inv,score=model
 r,ph,v=calculate(model,y);v=v.ravel()
 # independent weighted regression with full dummy variables
 h=np.c_[H,Z[:,:2]]
 coef=np.linalg.lstsq(h*W,y*W.ravel(),rcond=None)[0]
 assert abs(np.linalg.norm(coef[-2:])-r)<1.e-8
 gain=np.linalg.norm(clean(W.ravel()*y))**2-np.linalg.norm((y-h@coef)*W.ravel())**2
 assert abs(gain-v[0])<1.e-7
 alt=v[1:].argmax()+1
 centered=clean(W.ravel()*y)/W.ravel()
 out=dict(src=src,span=period,rows=len(y),nights=len(np.unique(t.astype(int))),days=np.ptp(t),amp=r,phase=ph,peak=labels[np.argmax(v)],alt=labels[alt],gain_ratio=v[0]/v[alt],varfrac=v[0]/np.linalg.norm(centered*W.ravel())**2)
 if full:
  n=8192
  for lag in [7,14,31]:
   group=groups(np.floor((t-T0)/lag))
   signs=rng.choice([-1.,1.],(group.shape[1],n))
   values=(score[0]*centered)@group@signs
   out['p'+str(lag)]=(1+np.count_nonzero((values**2).sum(0)>=v[0]))/(n+1)
  residual=y-h@coef
  base=score.reshape(-1,len(y))@residual
  phase0=rng.uniform(0,2*np.pi,n)
  for amplitude in [amp,.010]:
   trial=amplitude*np.vstack([np.cos(phase0),np.sin(phase0)])
   values=base[:,None]+score.reshape(-1,len(y))@Z[:,:2]@trial
   detected=np.argmax((values.reshape(len(freqs),2,n)**2).sum(1),axis=0)==0
   out['aliaswin'+str(round(amplitude*1000))]=int(detected.sum())
   # random signs on 14-day residual blocks
   group=groups(np.floor((t-T0)/14))
   noise=(score.reshape(-1,len(y))*residual)@group@rng.choice([-1.,1.],(group.shape[1],n))
   z=noise+score.reshape(-1,len(y))@Z[:,:2]@trial
   a0=np.linalg.norm(np.linalg.solve(score[0]@Z[:,:2],z[:2]),axis=0)
   out['blockwin'+str(round(amplitude*1000))]=int(np.sum((np.argmax((z.reshape(len(freqs),2,n)**2).sum(1),axis=0)==0)&(a0>=.010)))
  j=labels.index('Gaia')
  more=[]
  for label,f,power in zip(labels,freqs,v):
   more.append(dict(src=src,span=period,label=label,days=1/f,ratio=power/v[0],window_minus=abs(np.average(np.exp(2j*np.pi*t*(f-freq)),weights=W.ravel()**2)),window_plus=abs(np.average(np.exp(2j*np.pi*t*(f+freq)),weights=W.ravel()**2))))
  return out,more
 return out
def run(src):
 t,y,k=ground(src)
 pieces=[];parts=[];peaks=[]
 for period,idx in [('future',t>end),('overlap',t<=end),('whole',t>0)]:
  if sum(idx)<30 or np.ptp(t[idx])<3*P:continue
  row,z=series(src,t[idx],y[idx],k[idx],period)
  pieces.append(row);peaks.extend(z)
 idx=t>end
 for year in np.unique(years(t[idx])):
  for lab,v in [('only',years(t)==year),('omit',years(t)!=year)]:
   ok=idx&v
   if sum(ok)<20 or np.ptp(t[ok])<2*P:continue
   parts.append(series(src,t[ok],y[ok],k[ok],lab+str(year),full=False))
 return pieces,parts,peaks
if __name__=='__main__':
 from concurrent.futures import ThreadPoolExecutor
 with ThreadPoolExecutor(3)as pool:batch=list(pool.map(run,['ASASg','zg','zr']))
 for name,q in zip(['results','season','alias'],zip(*batch)):save(name,sum(q,[]))
