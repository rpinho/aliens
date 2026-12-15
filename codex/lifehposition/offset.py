from robust import annual
from score import *
def openpaths(b):
 eligible={}
 for m in methods:
  d=[q for q in read(f'validation{b}')if q['m']==m and q['test'].startswith('sep')]
  zero=next(r for r in d if r['test']=='sep0')
  good=[r for r in d if r['usable']=='1']
  if good and float(zero['rate'])<.05:eligible[m]=min(int(q['test'][3:])for q in good)
 return eligible
def analyzeoffset(b,extract=False):
 ok=openpaths(b)
 if not ok:print('closed',b);return
 if extract:stamps(b,True)
 reduce(b,True)
 D=months(b,True)
 assert len(D)==1
 s,e,y,snr=D[0]
 assert s==ID
 v=fractional(b)
 med={int(q['vid']):10**(-.4*float(q['mag']))for q in read('clean')if q['b']==str(b)and q['group']=='clear'}
 flux=np.array([med[int(q['vid'])]for q in epochs])
 un=np.array([float(q[f'W{b}'])for q in epochs])
 sig=np.array([float(q[f'W{b}_e'])for q in epochs])
 alt=un.copy()
 for r in read('visits'):
  z=float(r['mjd']);j=np.argmin(abs(dates-z))
  if abs(dates[j]-z)<7:alt[j]=float(r[f'w{b}mJy'])/1.e3
 out=[];loro=[];phot=[];detail=[];frames_out=[]
 rng=np.random.default_rng(8871+b)
 samples=un+rng.normal(size=(8192,len(un)))*np.hypot(sig,.01*un)
 W=1-np.min(samples,axis=1)[:,None]/samples
 d=design(v,e);X=W[:,e]@d['P'];row=X/np.sum(X*X,axis=1)[:,None]
 ref=srcmonths(b)
 img=np.load(tag(b,True)+'.npz')
 pts=read('adjusted_'+tag(b,True));pix=img['pix'][[int(p['row'])for p in pts]]
 for j,m in enumerate(methods):
  if m not in ok:continue
  V=y[:,j]
  u=row@V
  norms=np.linalg.norm(u,axis=1)
  radii=np.quantile(norms,[.005,.025,.5,.975,.995])
  phot.append(dict(b=b,m=m,n=len(norms),q005=radii[0],q025=radii[1],q50=radii[2],q975=radii[3],q995=radii[4]))
  err=np.linalg.norm(d['P']@V,axis=1);higherr=np.argsort(err)[-2:]
  for l,frac,H,M in [('nominal',v,V,np.ones(len(e),bool)),('parallax',v,V-annual()[e],np.ones(len(e),bool)),('raw_median',1-flux.min()/flux,V,np.ones(len(e),bool)),('unwise',1-alt.min()/alt,V,np.ones(len(e),bool)),('drop_two',v,V,~np.isin(np.arange(len(e)),higherr)),('jan',v,V,sense[e]==0),('aug',v,V,sense[e]==1)]:
   A=design(frac,e[M]);a=A['simple']@H[M]
   out.append(dict(b=b,m=m,test=l,n=M.sum(),snr=snr,u=a[0],v=a[1],radius=np.linalg.norm(a),R=A['R'],peak=frac[e[M]].max(),peak_shift=np.linalg.norm(a)*frac[e[M]].max(),rms=np.sqrt(np.mean((A['P']@H[M])**2))))
  for i,k in enumerate(e):
   sel=np.arange(len(e))!=i
   z=design(v,e[sel]);q=z['simple']@V[sel]
   loro.append(dict(b=b,m=m,omit=k,u=q[0],v=q[1],radius=np.linalg.norm(q),R=z['R']))
  q=d['simple']@V;rad=np.linalg.norm(q)
  R=np.array([d['R'],0.])
  for ratio in [.25,.50,.75,1.]:
   naive=R+q/ratio
   detail.append(dict(b=b,m=m,fraction=ratio,along=naive[0],cross=naive[1],dist2010=np.linalg.norm(naive-[-6*speed,0]),dist2026=np.linalg.norm(naive-[10*speed,0]),detect_at=ok[m]/ratio))
  # Test subpixel residuals against actual predicted phase at each exposure.
  Z=np.array([[float(q[k])for k in (('ga_u','ga_v')if j==0 else ('mo_u','mo_v'))]for q in pts])
  for k in [0,1]:
   for side in [-1,1]:
    used=np.sign(pix[:,5+k])==side
    visit=pix[used,1].astype(int)
    h=design(v,visit);p=h['simple']@Z[used]
    frames_out.append(dict(b=b,m=m,axis=k,sign=side,n=used.sum(),visits=len(np.unique(visit)),u=p[0],v=p[1],radius=np.linalg.norm(p)))
  print(b,m,len(e),snr,q,rad,R,flush=True)
 save(f'offset{b}',out);save(f'omit{b}',loro);save(f'phot{b}',phot);save(f'geometry{b}',detail);save(f'phase{b}',frames_out)
if __name__=='__main__':analyzeoffset(int(sys.argv[1]),'--extract'in sys.argv)
