from score import *
from offset import openpaths
from scipy import stats
from scipy.interpolate import interp1d
from astropy.coordinates import SkyCoord
from astropy import units as u
def fresh(b):
 d=force(b)
 F=fractional(b);P=d['P'];Rstar=d['R'];odds=F/(1-F)
 assert len(F)==20 and (F>=0).all() and F.max()<.5
 C=np.linalg.lstsq(np.column_stack([np.ones(len(t)),sense,F,-t*speed*F]),-speed*t,rcond=None)[0][-1]
 assert abs(C-d['C'])<1.e-10
 V=np.column_stack([np.ones(len(t)),sense,F])
 aux=np.linalg.lstsq(V,speed*t*F,rcond=None)[0]
 assert abs(aux[2]-Rstar)<1.e-7
 # Numerical least square fit to random synthetic sky coordinates.
 rng=np.random.default_rng(91352+b);N=16384
 R=rng.uniform(-1400,1400,(N,2));A=rng.uniform(-120,120,(N,2));B=rng.uniform(-120,120,(N,2))
 Y=(R[:,None,:]-np.column_stack([speed*t,np.zeros_like(t)]))*F[None,:,None]+A[:,None]+B[:,None]*sense[None,:,None]
 result=np.einsum('k,nkj->nj',d['simple'],Y)
 error=np.max(abs(result-R+[d['R'],0]))
 assert error<1e-7
 # Reverse paired positions, nuisance constants per orientation preserved.
 rev=np.einsum('k,nkj->nj',d['simple'],Y[:,::-1,:])
 # Observe positions at random angles, shuffle across epochs within direction.
 YY=Y.copy()
 for direct in [0,1]:
  mask=sense==direct;sample=YY[:,mask];order=rng.random(sample.shape[:2]).argsort(1)
  YY[:,mask]=np.take_along_axis(sample,order[:,:,None],axis=1)
 z=np.einsum('k,nkj->nj',d['simple'],YY)
 save(f'check{b}',[dict(b=b,R=Rstar,C=C,peak=F.max(),rms=np.sqrt(np.mean((P@(F*(Rstar-speed*t)))**2)),trials=N,maxerr=error,reverse=np.median(np.linalg.norm(result-rev,axis=1)),shuffle=np.median(np.linalg.norm(result-z,axis=1)))])
 ok=openpaths(b)
 if not ok:return
 f=np.load(tag(b,True)+'.npz');pix=f['pix'];head=f['headers'];records=read(tag(b,True))
 frames0=frames(b);vis=defaultdict(list);check=[]
 g=G[ID];ra,dec=float(g['ra']),float(g['dec'])
 for r in records:
  i=int(r['frame']);j=int(r['visit']);row=pix[int(r['row'])]
  hh=fits.Header.fromstring(head[i].decode('ascii'));w=WCS(hh,naxis=2)
  assert int(hh['BAND'])==b and ((np.sign(hh['CD1_1'])==1)==(sense[j]==0))
  p=w.all_pix2world([[row[3]+float(r['x']),row[4]+float(r['y'])]],0)[0]
  ast=np.array([p[0]-ra,p[1]-dec])*[np.cos(np.deg2rad(dec)),1]*3.6e6-motion([ID])[0]*(frames0[i]['mjd']-57388.5)/365.25
  check.append(np.max(abs(ast-[float(r['ga_e']),float(r['ga_n'])])))
 assert max(check)<.05, max(check)
 theta=np.tile([1.,0.],(len(t),1));theta[:,1]=sense
 out=[]
 dat=read('adjusted_'+tag(b,True));main={q['m']:q for q in read(f'offset{b}') if q['test']=='nominal'}
 for m in ok:
  keys=('ga_u','ga_v')if m=='gauss'else('mo_u','mo_v')
  samples=defaultdict(list)
  for r in dat:samples[int(r['visit'])].append([float(r[k])for k in keys])
  ix=sorted(i for i in samples if len(samples[i])>=2)
  cut=np.stack([np.median(samples[i],axis=0)for i in ix]);coeff=np.linalg.lstsq(V[ix],cut,rcond=None)[0]
  assert np.max(abs(coeff[-1]-[float(main[m][k])for k in ['u','v']]))<1e-5
  trials=[r for r in read(f'field_stats{b}')if r['m']==m]
  control=np.array([[float(r[k])for k in ['disp_u','disp_v','snr']]for r in trials])
  x=np.linalg.norm(control[:,:2],axis=1)
  high=control[:,-1]>=float(main[m]['snr'])/2
  n=len(ix);press=[]
  for q in ix:
   a=np.array([i for i in ix if i!=q]);sel=np.array([i!=q for i in ix])
   beta=np.linalg.lstsq(V[a],cut[sel],rcond=None)[0][-1]
   press.append(np.linalg.norm(beta))
  R=np.linalg.norm(coeff[-1]);out.append(dict(b=b,m=m,n=n,wcsmax=max(check),along=coeff[-1,0],across=coeff[-1,1],controls=len(x),larger=int((x>=R).sum()),bright=high.sum(),bright_larger=int((x[high]>=R).sum()),drop_min=min(press),drop_max=max(press)))
 save(f'second{b}',out)
def limits():
 rows=[]
 for b in [2,1]:
  for q in read(f'validation{b}'):
   if not q['test'].startswith('sep')or q['m']!='gauss':continue
   k=int(q['hits']);n=int(q['requested'])
   interval=stats.binomtest(k,n).proportion_ci(.95)
   rows.append(dict(b=b,which=q['test'],k=k,n=n,lo=interval.low,hi=interval.high))
 save('sample',rows)
if __name__=='__main__':
 if len(sys.argv)>1:fresh(int(sys.argv[1]))
 else:fresh(2);fresh(1);limits()
