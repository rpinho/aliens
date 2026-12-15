from verify import *
from explore import measurements
def verify_fixed():
 seq=read('area.csv');assert len(seq)==25
 def f(w,t):
  S=basis(w)
  hot=9.13722972293*planck(w,t)/planck(5.,1000.)*10**(-.4*.016*3.1*np.interp(w,wl,dust))
  return S[0]+9.13803*S[2]+hot
 def temp(date):
  q=min(seq,key=lambda r:abs(float(r['epoch'])-date))
  assert abs(float(q['epoch'])-date)<5
  return float(q['tw'])
 def mag(name,T):
  if name.startswith('W'):w,r,_=np.loadtxt(name+'.txt').T
  else:
   a=Table.read('pass/'+name+'.xml',format='votable')
   w=np.array(a['Wavelength'])/10000;r=np.array(a['Transmission'])
  q=weight(w,r)
  zeropt=3.631e6 if name in ['g','r','i']else ((np.interp(w*1e4,v['WAVELENGTH'],v['FLUX'])*(w*1e4)**2/2.99792458e18*1e26)@q)
  return -2.5*np.log10((f(w,T)@q)/zeropt)
 residuals=[]
 for q in read('residuals.csv'):
  src=q['source'];b=q['band']
  if src=='AllWISE':continue
  if src=='ZTF':
   t=float(q['t']);T=temp(-1)
   pair=['r','i']if b=='i'else ['g','r']
   if b=='i':coef=next(float(r['coeff'])for r in read('optical.csv')if abs(float(r['mjd'])-t)<.001)
   else:coef=next(float(r['c'])for r in read('measure.csv')if r['band']=='z'+b and r['method']=='psf')
   pred=mag(b,T)-coef*(mag(pair[0],T)-mag(pair[1],T))
  else:
   T=temp(float(q['t']));pred=mag(b,T)
  gap=pred-float(q['obs']);allow=.20 if b=='W4'else .1
  assert abs(gap)<=allow
  residuals.append(dict(source=src,mjd=q['t'],band=b,T=T,delta=gap))
 write('area_residuals.csv',residuals)
 r=read('cert_spex.csv')
 for q in read('candidate.csv'):
  if q['detector']=='3':
   u=1e9*np.deg2rad(6.15/3600)**2
   r.append(dict(d='3',w=q['wavelength'],aperture=u*float(q['aperture']),epsf=u*float(q['epsf'])))
 lab=np.load('lab.npz');stress=[]
 for q in r:
  lam=float(q['w']);d=q['d'];centers=lab['center'+d][:,1]
  j=np.argmin(abs(centers-lam));mid=centers[j]
  w,R=np.array(sorted(lab['Cent'+d][j].tolist())).T
  ok=abs(w-mid)<3*lab['center'+d][j,2];w=w[ok]-mid+lam
  pred=f(w,temp(-1))@weight(w,np.maximum(0,R[ok]))
  for key in ['aperture','epsf']:
   obs=float(q[key])
   stress.append(max(obs/pred,pred/obs))
 print('constant-area worst IR factor',max(stress),'optical',max(abs(q['delta'])for q in residuals if q['source']=='ZTF'))
 assert max(stress)<1.25
if __name__=='__main__':verify_fixed()
