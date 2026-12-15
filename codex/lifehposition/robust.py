from score import *
from astropy.time import Time
from astropy.coordinates import get_body_barycentric
def annual():
 a,d=np.deg2rad(position([ID])[0])
 east=np.array([-np.sin(a),np.cos(a),0.])
 north=np.array([-np.sin(d)*np.cos(a),-np.sin(d)*np.sin(a),np.cos(d)])
 P=get_body_barycentric('earth',Time(dates,format='mjd',scale='tdb')).xyz.value.T
 return -P@np.stack([east,north],axis=1)@rot*float(G[ID]['parallax'])
def tests(b,s):
 _,e,y,snr=s;v=fractional(b);d=design(v,e)
 med={int(q['vid']):10**(-.4*float(q['mag']))for q in read('clean')if q['b']==str(b)and q['group']=='clear'}
 flux=np.array([med[int(q['vid'])]for q in epochs])
 un=np.array([float(q[f'W{b}'])for q in epochs])
 sig=np.array([float(q[f'W{b}_e'])for q in epochs])
 alt=un.copy()
 for r in read('visits'):
  z=float(r['mjd']);j=np.argmin(abs(dates-z))
  if abs(dates[j]-z)<7:alt[j]=float(r[f'w{b}mJy'])/1.e3
 out=[];loro=[];phot=[];grid=[]
 rng=np.random.default_rng(8871+b)
 samples=un+rng.normal(size=(8192,len(un)))*np.hypot(sig,.01*un)
 W=1-np.min(samples,axis=1)[:,None]/samples
 D=np.broadcast_to(d['B'],(len(W),len(e),4)).copy()
 D[:,:,2]=W[:,e];D[:,:,3]=W[:,e]*(-speed*t[e])
 row=np.linalg.pinv(D)[:,-1]
 for j,m in enumerate(methods):
  V=y[:,j]
  trial=row@V[:,0]
  rngs=np.quantile(trial,[.005,.025,.5,.975,.995])
  phot.append(dict(b=b,m=m,n=len(trial),q005=rngs[0],q025=rngs[1],q50=rngs[2],q975=rngs[3],q995=rngs[4]))
  err=np.linalg.norm(d['P']@V,axis=1);higherr=np.argsort(err)[-2:]
  for l,frac,H,M in [('nominal',v,V,np.ones(len(e),bool)),('parallax',v,V-annual()[e],np.ones(len(e),bool)),('raw_median',1-flux.min()/flux,V,np.ones(len(e),bool)),('unwise',1-alt.min()/alt,V,np.ones(len(e),bool)),('drop_two',v,V,~np.isin(np.arange(len(e)),higherr)),('jan',v,V,sense[e]==0),('aug',v,V,sense[e]==1)]:
   A=design(frac,e[M]);a=A['w']@H[M]
   out.append(dict(b=b,m=m,test=l,n=M.sum(),eta=a[0],cross=a[1],C=A['C'],R=A['R'],norm=1/np.linalg.norm(A['w'])))
  for i,k in enumerate(e):
   sel=np.arange(len(e))!=i
   z=design(v,e[sel]);q=z['w']@V[sel]
   loro.append(dict(b=b,m=m,omit=k,eta=q[0],cross=q[1],C=z['C']))
  for beta in [0,.025,.05,.10,.20,.35,.50]:
   for eta in [0,.25,.5,.75,1.]:
    f=(eta*v+beta*(1-v))[e]
    M=d['P'];response=M@(V+np.column_stack([f*speed*t[e],np.zeros(len(e))]))
    value=M@f
    r=np.zeros(2)if np.linalg.norm(value)<1e-9 else (value@response)/(value@value)
    residual=response-value[:,None]*r
    ideal=eta+beta*(d['C']-1)
    us=np.arange(-1500.,1501.,25)
    fit=np.array([[np.linalg.norm(response-value[:,None]*[x,l])for x in us]for l in us])
    i,k=np.unravel_index(np.argmin(fit),fit.shape)
    grid.append(dict(b=b,m=m,eta=eta,beta=beta,expected=ideal,peak=f.max(),u=r[0],v=r[1],rms=np.sqrt(np.mean(np.sum(residual**2,axis=1))),u_grid=us[k],v_grid=us[i],rms_grid=fit[i,k]/np.sqrt(len(e))))
 save(f'robust{b}',out);save(f'omit{b}',loro);save(f'phot{b}',phot);save(f'grid{b}',grid)
