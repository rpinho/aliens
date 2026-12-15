from calibration import *

def necessary(x,w,f,unchanged,cap,fac,alpha):
 # Ignore r and all but individual IR-->g constraints. Use only D3 as an upper flux bound for monotonicity in the gain.
 # Earlier E is bounded below by the color. Propagated g flux rises until E=cap*dt,
 # then declines since the optical attenuation derivative dominates both IR bands.
 ix,ir,_=bounds(w[unchanged],f[unchanged],fac)
 tx,mags,_=optical_obs()
 _,_,_,curve,err=lines('PS1')
 vals=curve[ix,ir,0];err=err[ir,0]
 deriv=np.min(np.diff(vals,axis=1)/.005,axis=1)-8*err/.005
 select=abs(x-61069.66197)<.004
 k=ext(w[select].ravel())[ir].reshape(-1,3,2)
 assert (deriv>2.5/np.log(10)*k[:,:,0].max(1)).all()
 y=np.log(f[select]/bb(w[select],temps[ix,None,None]))
 travel=(tx[0]-x[select])*cap
 def ok(v):
  lower=(y[:,:,1]-y[:,:,0]-v-2*np.log(fac))/(k[:,:,0]-k[:,:,1])
  e0=np.maximum(lower,travel)
  es=np.minimum(3,e0-travel)
  norm=y[:,:,0]+alpha*v+k[:,:,0]*e0+np.log(fac)+travel
  pos=es/.005;j=np.minimum(pos.astype(int),599);i=np.arange(len(j))[:,None]
  bright=vals[i,j]+(pos-j)*(vals[i,j+1]-vals[i,j])-err[:,None]-2.5*np.log10(np.exp(norm))
  return np.any(np.all((e0<=3)&(bright<=mags[0]+.1+1.e-7),axis=1))
 a,b=0.,1.
 assert ok(b)
 for _ in range(36):
  v=(a+b)/2
  if ok(v):b=v
  else:a=v
 return np.exp(a)

m=read('models.csv');h=read('histories.csv');assert len(h)==57*len(m)==57*32
d=inputs(True)[ID];out=[]
for n,q in enumerate(m):
 path=h[57*n:57*(n+1)]
 assert all(all(z[k]==q[k]for k in ['method','mode','factor','cap'])for z in path)
 fct=float(q['factor']);cap=float(q['cap']);gain=float(q['verified_ratio'])
 assert 1<=float(q['min_ratio'])<=gain+1e-8
 t,s,e=[np.array([float(z[k])for z in path])for k in ['time','lnscale','ebv']]
 assert np.all(np.diff(t)>0)and e.min()>=-1e-6 and e.max()<=3.+1e-6
 speed=np.max(abs(np.diff([e,s]))/np.diff(t))
 assert speed<=cap+1e-6
 meth=q['method'];mode=q['mode']
 x,w,f,p=samples(change(d if meth=='aperture'else profile(d),meth,'234'))
 assert np.bincount(p).tolist()==[0,20,19,16],np.bincount(p)
 act=p==3 if mode=='all'else abs(x-61069.66197)<.004
 assert (p[act]==3).all()and act.sum()==(16 if mode=='all'else 3)
 alpha=dict(D6=0,D3=1,split=.5,all=.5)[mode]
 low=necessary(x,w,f,~act,cap,fct,alpha)
 assert low<=gain+1e-6
 new=f.copy()
 new[act,0]*=gain**alpha
 new[act,1]/=gain**(1-alpha)
 assert np.allclose((new[:,0]/new[:,1])/(f[:,0]/f[:,1]),np.where(act,gain,1))
 tx,mags,_=optical_obs()
 ii=np.abs(t[:,None]-np.r_[x,tx]).argmin(axis=0)
 assert np.max(abs(t[ii]-np.r_[x,tx]))<1.e-8
 a=path[0];j=ii[:-2]
 k=ext(w.ravel())[list(rv).index(float(a['rv']))].reshape(w.shape)
 pred=bb(w,float(a['T']))*np.exp(s[j,None]-k*e[j,None])
 worst=np.maximum(pred/new,new/pred).max()
 adj=direct(a,s[ii[-2:]],e[ii[-2:]],'PS1')
 assert worst<=fct+1e-6 and np.max(abs(adj-mags))<=.100001
 out.append(dict(**q,single_g_bound=low,g=adj[0],r=adj[1],worst=worst,speed=speed))
write('certificates.csv',out)
