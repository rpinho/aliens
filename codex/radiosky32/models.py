from geometry import *
def main():
 t,k,y,time,v,z=data()
 mask=np.arange(32)!=10;all_=np.ones(32,bool)
 a=ridge(cuts(y,k,np.arange(32),np.zeros(32,int)),1.)
 b=ridge(cuts(y,k,np.arange(32),np.zeros(32,int)),.65)
 f=grid+(k-8192+a[:,0])*DF
 fn=grid+(k-8192+b[:,0])*DF
 assert np.allclose((f-grid)[[0,-1]],[-332.2606,1030.2651],atol=.001)
 # From archived radioclock joins.txt, scans 34 and 36 alone failed to beat all 36 controls.
 strong=mask&(np.arange(32)!=8)
 rng=np.random.default_rng(114)
 for name,sel,obs in [('without36',mask,f),('all',all_,f),('strong',strong,f),('narrow',mask,fn),('late',np.arange(32)>=19,f)]:
  print('group',name,sel.sum())
  for s in [1,-1]:
   F=(obs if s==1 else 2*1725585937.5-obs)[sel]
   V=v[sel]
   for lim in [True,False]:
    Z=z[sel]if lim else None
    m,n,e=solve(F,V,Z)
    idx=np.flatnonzero(sel)+26
    lo,hi=idx[np.argmin(e)],idx[np.argmax(e)]
    info='passes '+' '.join(str(w)for w in [1,2,4,8]if m<=w*abs(DF))
    print('sign',s,'visible',lim,'worst Hz, bins',round(m,5),round(m/abs(DF),4),'extremes',lo,hi,info)
    if name!='without36':continue
    m1=independent(n,F,V,Z)
    assert abs(m1-m)<.0001
    rot=np.linalg.qr(rng.normal(size=(3,3)))[0]
    m2=solve(F,V,Z,R=rot)[0]
    assert abs(m2-m)<1e-4
    q=SkyCoord(np.arctan2(n[1],n[0])*u.rad,np.arcsin(n[2])*u.rad)
    assert np.allclose(q.cartesian.xyz.value,n,rtol=0,atol=1e-7)
    beta=q.radial_velocity_correction(obstime=time[sel],location=site).to_value(u.m/u.s)/299792458.
    opposite=error(np.array([1.]),F,beta[:,None])
    shifted=solve(F,V,Z,anchor=7)[0]
    target=SkyCoord(js[6]['header']['src_raj']*15,js[6]['header']['src_dej'],unit='deg').cartesian.xyz.value
    print('anchored 33',round(shifted,5),'target unconstrained',round(max(abs(error(target,F,V))),5),'relativistic worst change',round(max(abs(opposite-e)),6))
    assert max(abs(opposite-e))<.1
 # Relaxation without a fixed direction norm, rest frequency tied to a constant,
 # or stable oscillator. Add polynomial drifts to an affine Doppler fit.
 T=t[mask]/1e4
 prev=1e6
 for deg in [0,1,2,3]:
  mat=np.c_[np.vander(T,deg+1),v[mask]*1e6]
  mat=np.linalg.qr(mat,mode="reduced")[0]
  rhs=f[mask]-grid
  fit=linprog(np.r_[np.zeros(mat.shape[1]),1.],A_ub=np.c_[np.vstack([mat,-mat]),-np.ones(2*len(T))],
   b_ub=np.r_[rhs,-rhs],bounds=(None,None),method='highs')
  assert fit.success and abs(max(abs(mat@fit.x[:-1]-rhs))-fit.fun)<1e-5
  assert fit.fun<=prev+1e-6
  prev=fit.fun
  print('relaxed Doppler + polynomial degree',deg,'lower bound Hz',round(fit.fun,5))
if __name__=='__main__':main()
