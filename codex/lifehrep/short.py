from evaluate import *
def bridge(arg,name,factor,mode,epoch=61069.66197):
 x,w,f,_=samples(arg)
 i=np.argmin(abs(x-epoch))
 X,M,C=optical_obs()
 t,r,a=bounds(w,f,factor)
 u,v=[q[:,i]for q in a['ebv']]
 k=ext(w[i])[r]
 y=np.log(f[i])-np.log(bb(w[i],temps[t,None]))
 z=lines(mode)
 slope=np.min(np.diff(z[3],axis=-1)/np.diff(eg),axis=-1)
 # Include max change between adjacent samples via second derivative bound.
 err=z[4]
 assert np.all(slope[t,r]-8*err[r]/.005>2.5/np.log(10)*k.max(1)[:,None])
 results=[]
 for j in [0,1]:
  gap=X[j]-x[i]
  assert gap>0
  def bright(L):
   e=np.clip(gap*L,u,v)
   scale=(y+k*e[:,None]+np.log(factor)).min(1)+L*gap
   e=np.maximum(e-L*gap,0)
   pos=e/.005;ix=np.minimum(np.floor(pos).astype(int),599)
   g=z[3][t,r,j,ix];h=z[3][t,r,j,ix+1]
   return g+(pos-ix)*(h-g)-2.5/np.log(10)*scale-err[r,j]
  for tol in [.10,.25]:
   l,h=0.,4.
   for _ in range(32):
    m=.5*(l+h)
    if min(bright(m))>M[j]+tol:l=m
    else:h=m
   results.append(dict(method=name,factor=factor,band=mode,tolerance=tol,filter=['g','r'][j],gap_h=gap*24,brightest_start=min(bright(0)),brightest_at025=min(bright(.25)),observed=M[j],rate=l))
 return results
def direct(q,s,e,mode):
 t0=float(q['T']);rv0=float(q['rv'])
 vals=[]
 for key in (['g','r']if mode=='PS1'else ['ZTF.g','ZTF.r']):
  p=Table.read('pass/'+key+'.xml',format='votable')
  z=np.array(p['Wavelength'])*1e-4
  b=np.array(p['Transmission'])/z
  mag=(np.exp(s[:,None]-e[:,None]*ext(z)[np.where(rv==rv0)[0][0]])*bb(z,t0))
  f=np.trapezoid(mag*b,z,axis=1)/np.trapezoid(b,z)
  vals.append(-2.5*np.log10(f/3.631e6))
 return np.diag(np.stack(vals))-((vals[0]-vals[1])*optical_obs()[2]if mode=='PS1'else 0.)
def verify():
 d=inputs(True)[ID];cases={'aperture':d,'epsf':profile(d)}
 rows=[]
 for key,arg in cases.items():
  for f in [1.25,1.30]:
   for mode in ['PS1','native']:rows+=bridge(arg,key,f,mode)
 write('short.csv',rows)
 path=read('schedule.csv')
 checked=[]
 for j in range(0,len(path),55):
  a=path[j:j+55];q=a[0]
  times=np.array([float(r['time'])for r in a])
  s=np.array([float(r['lnscale'])for r in a]);e=np.array([float(r['ebv'])for r in a])
  assert e.min()>-1e-7 and e.max()<=3+1e-6
  speed=np.max(np.abs(np.diff(np.stack([s,e])))/np.diff(times))
  assert speed<=float(q['speed'])+1e-6
  x,w,f,_=samples(cases[q['method']]);i=np.searchsorted(times,x)
  assert np.allclose(times[i],x,rtol=0,atol=1e-8)
  k=ext(w.ravel())[np.where(rv==float(q['rv']))[0][0]].reshape(w.shape)
  ratio=np.exp(s[i,None]-k*e[i,None])*bb(w,float(q['T']))/f
  worst=max(ratio.max(),1/ratio.min())
  assert worst<=float(q['factor'])+1.e-6
  tx,mag,c=optical_obs()
  ix=np.array([np.argmin(abs(times-t)) for t in tx])
  vals=direct(q,s[ix],e[ix],q['band'])
  assert np.max(abs(vals-mag))<=float(q['limit'])+1.e-6
  checked.append(dict(method=q['method'],factor=q['factor'],band=q['band'],tol=q['limit'],speed=speed,worst=worst,g=vals[0],r=vals[1]))
 write('certificates.csv',checked)
if __name__=='__main__':verify()
