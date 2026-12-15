from analyze import *
from scipy.signal import find_peaks
def periodogram(t,y,k,trend=0):
 s=years(t)
 H,W,clean,base,X,inv,score=project(t,k,s)
 if trend:
  H=np.column_stack([H,*[((t-t.mean())/100)**m for m in range(1,trend+1)]])
 U,l,V=np.linalg.svd(H*W,full_matrices=False);U=U[:,l>1.e-7]
 def center(z):return z-U@(U.T@z)
 z=center(y*W.ravel())
 f=np.r_[freq,np.arange(1/90,1/3,.0005)]
 M=design(t,f).reshape(len(t),-1)
 L=center(M*W).reshape(len(t),-1,2).transpose(1,0,2)
 params=np.linalg.lstsq(L[0],z,rcond=None)[0]
 Q,R=np.linalg.qr(L)
 Z=Q.transpose(0,2,1).reshape(-1,len(t))
 energy=lambda v:(v.reshape(len(f),2,-1)**2).sum(1)
 gain=energy(Z@z)[:,0]
 idx=gain.argmax()
 row=dict(n=len(t),nights=len(np.unique(t.astype(int))),duration=np.ptp(t),trend=trend,amp=np.linalg.norm(params),phase=delta(np.arctan2(params[1],params[0])/(2*np.pi)-phase),fit=gain[0]/(z@z),peak=1/f[idx],top=gain[idx]/(z@z),ratio=gain[0]/gain[idx])
 return row,(t,z,Z,f,gain,energy)
def test(arg):
 t,z,Z,f,gain,energy=arg
 rows=[]
 for lag in [7,14,31]:
  for origin in range(lag):
   group=groups(np.floor((t-T0-origin)/lag))
   rng=np.random.default_rng(8413+lag*10+origin)
   if group.shape[1]<=15:
    signs=2*((np.arange(2**(group.shape[1]-1))>>np.arange(group.shape[1])[:,None])&1)-1
   else:signs=rng.choice([-1,1],(group.shape[1],8192))
   low=Z[:2]@(z[:,None]*group)
   frac=np.mean(((low@signs)**2).sum(0)>=gain[0]*(1-1e-10))
   if origin==0:
    power=energy((Z@(z[:,None]*group))@signs)
    broad=np.mean(power.max(0)>=gain[0]*(1-1e-10))
    peak=np.mean(power.max(0)>=gain.max()*(1-1e-10))
   else:broad=peak=np.nan
   rows.append(dict(days=lag,origin=origin,trials=signs.shape[1],fixed=frac,scan=broad,scan_best=peak))
  v=[a['fixed']for a in rows if a['days']==lag]
  print(lag,min(v),np.median(v),max(v))
 save('origin',rows)
def main():
 t,y,k=ground('ASASg');ok=years(t)==2026
 t,y,k=t[ok],y[ok],k[ok]
 years0=np.floor((t-T0)/P)
 cases=[('all',np.ones(len(t),dtype=bool)),('F0245',np.char.find(k,'F0245')>=0),('F0301',np.char.find(k,'F0301')>=0)]
 for u in np.unique(years0):cases.append((f'drop_{int(u)}',years0!=u))
 cases.extend([('no10faint',y<np.quantile(y,.9)),('no10bright',y>np.quantile(y,.1)),('first_half',t<np.median(t)),('second_half',t>=np.median(t))])
 rows=[]
 for name,q in cases:
  for trend in [0,1,2]:
   row,arg=periodogram(t[q],y[q],k[q],trend)
   if name=='all'and trend==0:
    test(arg)
   rows.append(dict(cut=name,**row))
 save('y2026',rows)
if __name__=='__main__':main()
