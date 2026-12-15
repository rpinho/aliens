from baseline import *
def weights(v):
 # Keys cubic interpolation, convolution coefficients at sample locations −1..2.
 z=np.abs(np.arange(-1,3)[None,:]-v[:,None])
 return np.where(z<=1,1-2.5*z**2+1.5*z**3,np.where(z<2,2-4*z+2.5*z**2-.5*z**3,0))
def shift(a,u,v):
 # Shift the actual empirical cutout by (u,v) with zero background outside.
 m=len(a);center=np.arange(11)[None,:]
 ix=np.arange(m)[:,None,None];yy=center[None,0,:,None];xx=center[None,0,None,:]
 offx=np.floor(-u).astype(int);offy=np.floor(-v).astype(int)
 xw=weights(-u-offx);yw=weights(-v-offy)
 padded=np.pad(a,((0,0),(4,4),(4,4)))
 z=np.zeros((m,19,11))
 for j in range(4):
  z+=padded[ix,np.arange(19)[None,:,None],xx+offx[:,None,None]+j+3]*xw[:,j,None,None]
 out=np.zeros_like(a)
 for j in range(4):
  out+=z[ix,yy+offy[:,None,None]+j+3,xx]*yw[:,j,None,None]
 return out
def check():
 rng=np.random.default_rng(10789);z=rng.normal(size=(100,11,11))
 assert np.max(abs(z-shift(z,np.zeros(100),np.zeros(100))))<1e-12
 assert np.max(abs(z[:,:-1,1:]-shift(z,-np.ones(100),np.ones(100))[:,1:,:-1]))<1e-12
def fourier(a,u,v):
 m=len(a);n=24
 x=np.fft.rfftfreq(n);y=np.fft.fftfreq(n)
 phase=np.exp(-2j*np.pi*(x[None,None,:]*u[:,None,None]+y[None,:,None]*v[:,None,None]))
 z=np.fft.rfft2(a,s=(n,n),axes=(1,2))
 return np.fft.irfft2(z*phase,s=(n,n),axes=(1,2))[:,:11,:11]
def project(b,fft=False):
 check();D=srcmonths(b);rng=np.random.default_rng(590028+b)
 ids={q[0]for q in D}
 z=np.load(tag(b)+'.npz');P=z['pix'];images=z['im']
 adjusted=[r for r in read('adjusted_'+tag(b))if r['source'] in ids]
 measurements={int(r['row']):r for r in read(tag(b))if r['source']in ids}
 ix=np.array([int(r['row'])for r in adjusted]);rows=[measurements[i]for i in ix]
 assert len(ix)==len(set(ix))
 img=images[ix].astype(float);d=P[ix];J=d[:,7:].reshape(-1,2,2)
 e=d[:,1].astype(int)
 truth=[]
 base={ (r['source'],r['m']):r for r in truth}
 out=[];checks=[];detail=[]
 sky,amp,x0,y0,sigma=np.array([[float(q[k])for k in ['sky','amp','x','y','sigma']]for q in rows]).T
 width=sigma[:,None,None]
 xx=X-x0[:,None,None];yy=Y-y0[:,None,None]
 gauss=amp[:,None,None]*np.exp(-(xx*xx+yy*yy)/(2*width*width))
 empirical=np.where(np.isfinite(img),img-sky[:,None,None],gauss)
 empirical*=np.clip(5.25-np.sqrt(xx*xx+yy*yy),0,1)
 # Refit original control, adding background using shift changes only.
 def recenter(m,sl):
  ok,Q,par=coords(m)
  y=np.full((len(m),2,2),np.nan)
  y[ok]=np.linalg.solve(J[sl][ok],(Q-d[sl][ok,None,5:7]).swapaxes(1,2)).swapaxes(1,2)@rot
  return y
 selected=sorted(ids)
 phi=rng.uniform(-np.pi,np.pi,len(selected));angle=dict(zip(selected,phi))
 ray=np.array([angle[r['source']]for r in adjusted])
 for clock,v in paths(b):
  R=design(v,np.arange(len(t)))['R']
  truth=analyze(b,D,v)
  base={ (r['source'],r['m']):r for r in truth}
  scenarios=[('mid',R,0.,1.,1.,0.)]
  if clock in ('S100','S95','S90','low9313','adverse9830','adverse9313','S80','brighter9830','brighter9313'):
   scenarios.extend([('plus',R+500,0.,1.,1.,0.),('minus',R-500,0.,1.,1.,0.),('up',R,500.,1.,1.,0.),('down',R,-500.,1.,1.,0.),('random',R+500*np.cos(ray),500*np.sin(ray),1.,1.,0.)])
  method='empirical'
  for label,along,cross,drift,eta,beta in scenarios:
   if method=='analytic'and label not in ['evasive','2010','2026','base10','steady25']:continue
   if label=='aligned':along=0
   sep=np.column_stack([along-speed*t[e]*drift,np.full(len(e),cross)])@rot.T
   o=np.einsum('kij,kj->ki',J,sep)
   F=v[e]*eta+(1-v[e])*beta
   delta=F/(1-F)
   change=np.empty((len(img),2,2))
   for i in range(0,len(img),1000):
    sl=slice(i,i+1000);u,w=o[sl].T
    if method=='empirical':extra=(fourier if fft else shift)(empirical[sl],u,w)
    else:extra=amp[sl,None,None]*np.exp(-((xx[sl]-u[:,None,None])**2+(yy[sl]-w[:,None,None])**2)/(2*width[sl]**2))
    after=img[sl]+delta[sl,None,None]*extra
    c=recenter(after,sl)
    before=np.array([[float(r[k])for k in ('ga_e','ga_n','mo_e','mo_n')]for r in rows[sl]]).reshape(-1,2,2)@rot
    change[sl]=c-before
   pts=[]
   for i,r in enumerate(adjusted):
    if not np.isfinite(change[i]).all():continue
    q=r.copy()
    for k,val in zip(['ga_u','ga_v','mo_u','mo_v'],change[i].ravel()):q[k]=float(r[k])+val
    pts.append(q)
   result=analyze(b,collapse(pts),v)
   for m in methods:
    rr=[s for s in result if s['m']==m]
    n=len(rr);hits=sum(q['eta']>.5 for q in rr)
    actual=np.array([q['eta']for q in rr]);prior=np.array([base[q['source'],m]['eta']for q in rr])
    predicted=np.array([drift*(eta+beta*(q['C']-1))for q in rr])
    error=actual-prior-predicted
    geom=np.array([[q['disp_u']-base[q['source'],m]['disp_u'],q['disp_v']-base[q['source'],m]['disp_v']]for q in rr])
    for q,a,orig,truth0 in zip(rr,actual,prior,predicted):
     detail.append(dict(b=b,m=m,kernel=method,test=clock+label,source=q['source'],actual=a,before=orig,expected=truth0,delta=a-orig,disp_u=q['disp_u'],disp_v=q['disp_v']))
    out.append(dict(b=b,m=m,kernel=method,test=clock+label,requested=len(ids),n=n,hits=hits,recovery=hits/len(ids),mean0=np.median(prior),mean1=np.median(actual),ideal=np.median(predicted),observed=np.median(actual-prior),offset=np.median(geom[:,0]),offside=np.median(geom[:,1]),bias=np.median(error),q90abs=np.quantile(abs(error),.90)))
   print(b,clock,label,len(pts),[q['hits']for q in out[-2:]],flush=True)
 suffix='fourier'if fft else 'cubic'
 save(f'{suffix}inject{b}',out);save(f'{suffix}indiv{b}',detail)
if __name__=='__main__':project(2,int(sys.argv[1]))
