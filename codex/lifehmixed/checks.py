from link import *
from scipy.stats import beta
def geometry():
 # Catch the earlier mistaken extra draw. For each coupling compare the measured change against the imposed offset.
 rng=np.random.default_rng(590030);rng.choice(allW,48,replace=False)
 bad=dict(zip(allW,rng.uniform(-np.pi,np.pi,len(allW))))
 phi=np.array([bad[s]for s in common]);ghost=.5*np.column_stack([np.cos(phi),np.sin(phi)])
 dpos=positions('random',common)-positions('fixed',common)
 assert len(allW)==107 and len(common)==65 and np.max(abs(np.linalg.norm(dpos,axis=1)-.5))<1e-12
 rows=[]
 for profile in ['epsf','gaussian','cubic','fourier']:
  d6=profile in ('epsf','gaussian')
  records=read(profile if d6 else 'w/'+profile+'indiv2')
  for mode in (('epsf','gaussian')if d6 else('gauss','moment')):
   def locate(label):
    if d6:data={r['source']:[float(r['u']),float(r['v'])]for r in records if r['mode']==mode and r['case']==label}
    else:data={r['source']:[float(r['disp_u'])*.001,float(r['disp_v'])*.001]for r in records if r['m']==mode and r['test']=='mixed'+label}
    return np.array([data[i]for i in common])
   fixed=locate('fixed')
   for label in ['random','plus','minus','up','down']:
    delta=locate(label)-fixed
    test=positions(label,common)-positions('fixed',common)
    error=np.linalg.norm(delta-test,axis=1);baderr=np.linalg.norm(delta-ghost,axis=1)
    if label=='random':assert np.median(error)<.1 and np.median(baderr)>.4
    assert np.median(np.sum(delta*test,axis=1))>.14
    rows.append(dict(profile=profile,mode=mode,case=label,median_error=np.median(error),p95_error=np.quantile(error,.95),broken=np.median(baderr)))
 save('geometry',rows)
def validation():
 for fn in ('control','holdout'):
  r=read('d/'+fn+'_measurements')
  assert np.max(abs(np.column_stack([arr(r,'east'),arr(r,'north')])@rot-np.column_stack([arr(r,'along'),arr(r,'across')])))<2e-9
  assert (np.digitize(arr(r,'mjd'),[61000.,61200.])+1==arr(r,'season')).all()
 sky=np.load('d/field.npz')
 jac=[]
 for h in sky['header']:
  w=WCS(fits.Header.fromstring(h.decode()))
  xy=w.wcs.crpix-1
  a,b=w.all_pix2world([xy],0)[0]
  scale=3600*np.array([np.cos(np.deg2rad(b)),1.])
  D=np.stack([(w.all_pix2world([xy+d],0)-w.all_pix2world([xy-d],0))[0]*scale/2 for d in ((1,0),(0,1))],axis=-1)
  pixel=np.linalg.solve(D,v*10)
  actual=w.all_world2pix([[a+10*v[0]/scale[0],b+10*v[1]/scale[1]]],0)[0]-xy
  jac.append(np.linalg.norm(actual-pixel))
 assert max(jac)<1e-4
 # Synthetic sky impulses and visit clocks evaluated with an independent linear solve.
 rng=np.random.default_rng(90304);N=32768
 f=wv;H=np.array([1-ss,ss]).T;B=np.column_stack([H,f,-speed*t*f])
 P=np.eye(len(t))-H@np.linalg.pinv(H)
 q=(P@f)/(f@P@f);R=q@(speed*t*f)
 A=rng.uniform(-1.,1.,N);Rstar=rng.uniform(-3.,3.,N)
 T=rng.uniform(.98,1.2,N);F=rng.uniform(.35,.55,N)
 early=(Rstar[:,None]-speed*t)*f*A[:,None]+rng.normal(size=(N,2))@H.T
 late=(Rstar-T)*F*A
 eta=early@np.linalg.pinv(B)[-1]
 L=(early@q-late/F)/(T-R)
 assert max(abs(L-A))<1e-11 and max(abs(eta-A))<1e-11
 assert abs(wisetable()[ID][2]-R)<1e-9
 # Scramble W2 residuals in time while preserving scan direction, and D6 by source.
 src=defaultdict(list)
 for r in read('w/months_field2'):src[r['source']].append(r)
 D=recent();out=[]
 for mw,md in methods:
  sims=[];pairs=[];cross=[]
  for k in common:
   w=src[k];e=arr(w,'visit').astype(int)
   y=arr(w,'mo_u'if mw=='moment'else'ga_u')*.001
   Y=np.tile(y,(1+N//len(common),1))
   for direction in (0,1):
    subset=ss[e]==direction
    Y[:,subset]=np.take_along_axis(Y[:,subset],rng.random(Y[:,subset].shape).argsort(1),1)
   C=D[md,k]
   shuffle=np.array([D[md,s] [0] for s in common])[rng.integers(len(common),size=len(Y))]
   f=wv[e]
   H=np.column_stack([1-ss[e],ss[e]]);P=np.eye(len(e))-H@np.linalg.pinv(H)
   q=(P@f)/(f@P@f);R=q@(speed*t[e]*f)
   eta=Y@np.linalg.pinv(np.column_stack([H,f,-speed*t[e]*f]))[-1]
   sims.extend(.6*eta+.4*(Y@q-C[0])/(C[2]-R))
   pairs.extend(.6*eta+.4*(Y@q-shuffle)/(C[2]-R))
   E,d,R1=wisetable_cache[k];j=int(mw=='moment');cross.append(.6*E[j,1]+.4*(d[j,1]-C[1])/(C[2]-R1))
  sims=np.array(sims);pairs=np.array(pairs)
  out.append(dict(mw=mw,md=md,max_wcs_pixel=max(jac),max_analytic_score=max(abs(L-A)),synthetic=N,n=len(sims),fp=(sims>.5).mean(),random=(pairs>.5).mean(),cross=np.sum(np.array(cross)>.5),positive=(sims>-.5).mean(),reverse=(sims>1.5).mean()))
 save('nulls',out)
wisetable_cache=wisetable()
def subgroups():
 data=read('scores')
 w={r['source']:float(r['snr']) for r in read('w/months_field2')}
 d={r['source']:float(r['peak_snr']) for r in read('d/control_summary')}
 rows=[]
 for interp in ['cubic','fourier']:
  for profile in ['epsf','gaussian']:
   bank=defaultdict(dict)
   for r in data:
    if interp==r['interp'] and profile==r['profile'] and r['mw']=='gauss'and r['md']=='epsf':bank[r['case']][r['id']]=float(r['score'])
   for a,b in [(0,0),(60,0),(0,40),(60,40),(100,80)]:
    ids=[s for s in common if w[s]>=a and d[s]>=b]
    if not ids:continue
    for name in ['null']+geom:
     vals=np.array([bank[name][s] for s in ids])
     h=(vals>.5).sum();n=len(vals)
     rows.append(dict(interp=interp,profile=profile,w=a,d=b,test=name,N=n,hit=h,rate=h/n,lo=beta.ppf(.025,h,n-h+1)if h else 0.,hi=beta.ppf(.975,h+1,n-h)if h<n else 1.,p05=np.quantile(vals,.05),p95=np.quantile(vals,.95),med=np.median(vals)))
 save('brightness',rows)
def leave():
 W=read('w/months_object2');D=read('d/holdout_measurements');rows=[]
 for mw,md in methods:
  j=int(mw=='moment')
  z=[r for r in D if r['mode']==md]
  for i in range(-1,len(W)):
   for h in [0,1,2,3]:
    A,B,R=wise(ID,[r for r in W if int(r['visit'])!=i])
    s=arr(z,'season')
    C=summary(s,np.column_stack([arr(z,'along'),arr(z,'across')]),fractions(arr(z,'wavelength')),speed*(arr(z,'mjd')-57388.5)/365.25,s!=h)
    S,L=combine(A[j],B[j],R,C)
    rows.append(dict(mw=mw,md=md,w=i,d=h,S=S,L=L[0],eta=A[j,0]))
 save('leave',rows)
if __name__=='__main__':geometry();validation();subgroups();leave()
