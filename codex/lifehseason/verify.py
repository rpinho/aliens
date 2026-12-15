from season import *
def direct(q,mjd,s,e):
 z=[]
 for key in ['r','i']:
  a=Table.read('pass/'+key+'.xml',format='votable')
  w=np.asarray(a['Wavelength'])*1.e-4
  b=np.asarray(a['Transmission'])/w
  k=ext(w)[list(rv).index(float(q['rv']))]
  model=bb(w,float(q['T']))*np.exp(s-k*e)
  z.append(np.trapezoid(model*b,w)/np.trapezoid(b,w))
 return z
def verify():
 out=[]
 path=read('histories.csv')
 for j,m in enumerate(read('models.csv')):
  rows=[q for q in path if int(q['id'])==j]
  assert bool(rows)==(m['result']=='yes')
  if not rows:continue
  a=rows[0];t,s,e=[np.array([float(r[k])for r in rows])for k in ['mjd','lnscale','ebv']]
  assert np.min(np.diff(t))>0 and np.min(e)>-1e-6 and np.max(e)<3+1e-6
  speed=np.max(abs(np.diff(np.stack([s,e])))/np.diff(t))
  assert speed<=.250001
  x,w,f=next((x,w,f)for label,x,w,f in cases(m['method'])if label==m['sample'])
  i=np.argmin(abs(t[:,None]-np.r_[x,tm]),axis=0)
  assert np.max(abs(t[i]-np.r_[x,tm]))<1e-7
  k=ext(w.ravel())[list(rv).index(float(a['rv']))].reshape(w.shape)
  ratio=bb(w,float(a['T']))*np.exp(s[i[:-1],None]-k*e[i[:-1],None])/f
  worst=np.maximum(ratio,1/ratio).max()
  assert worst<=float(m['fac'])+1e-6
  r,ii=direct(a,tm,s[i[-1]],e[i[-1]])
  val=-2.5*np.log10(ii*(r/ii)**(-float(m['c']))/3.631e6)
  assert abs(val-observed)<=float(m['tol'])+1e-6,(val,m)
  out.append(dict(id=j,temperature=a['T'],rv=a['rv'],worst=worst,speed=speed,model_i=val,delta=val-observed))
 write('checked.csv',out)
if __name__=='__main__':verify()
if __name__=='__main__':
 for coeff in [co,0.]:
  for r in [0,4]:
   for t in [4,26,65]:
    for j in [30,480,600]:
     fr,fi=direct(dict(T=temps[t],rv=rv[r]),0.,0.,grid[j])
     m=-2.5*np.log10(fi*(fr/fi)**(-coeff)/3.631e6)
     assert abs(curve(coeff)[0][t,r,j]-m)<1e-10
