from astropy.constants import c,h,k_B,sigma_sb
from astropy.io import fits
from astropy.table import Table
import numpy as np
from template import read,write
# Independent spectral integrands and unit conversion
v=fits.getdata('vega.fits',1)
a=fits.getdata('ckp00_4500.fits',1)
wave=a['WAVELENGTH'].astype(float)
surf=a['g45']*wave**2/2.99792458e18*1.e26
scale=26.8/np.interp(1e4*5000/4500,wave,surf)
wl,_,dust,*_=np.loadtxt('g23.csv',delimiter=',').T
def planck(w,T):
 freq=c.value/(w*1e-6)
 return np.pi*2*h.value*freq**3/c.value**2/np.expm1(h.value*freq/(k_B.value*T))*1.e29
def basis(w):
 st=np.interp(w*1e4,wave,surf)*scale
 return np.stack([st,planck(w,1000.)/planck(5.,1000.),planck(w,230.)/planck(5000/230.,230.)])*np.exp(-np.log(10)*.4*.016*3.1*np.interp(w,wl,dust))
def weight(w,r):
 q=r/w*.5*(np.r_[0,np.diff(w)]+np.r_[np.diff(w),0])
 return q/q.sum()
def filters():
 F={}
 for band in ['W1','W2','W3','W4','Ks','g','r','i']:
  if band.startswith('W'):x,r,_=np.loadtxt(band+'.txt').T
  else:
   tab=Table.read(f'pass/{band}.xml',format='votable')
   x=np.array(tab['Wavelength'])/10000;r=np.array(tab['Transmission'])
  q=weight(x,r)
  veg=np.interp(x*1e4,v['WAVELENGTH'],v['FLUX'])*(x*1e4)**2/2.99792458e18*1.e26
  F[band]=basis(x)@q/(3.631e6 if band in ['g','r','i']else veg@q)
 return F
def run():
 hist=read('candidate_history.csv')
 date=np.array([float(z['mjd'])for z in hist])
 warm=np.array([round(float(z['amp']),5)for z in hist])
 assert len(hist)==25 and date[-1]==-1
 cold=9.13803
 F=filters()
 def mag(b,j):return -2.5*np.log10(F[b]@[1,warm[j],cold])
 def lookup(t):
  j=np.argmin(abs(date-t));assert abs(date[j]-t)<5
  return j
 out=[]
 for src in ['visits','neowise','cryo','Ks','ZTF','AllWISE']:
  if src=='visits':seq=[(float(q['mjd']),[float(q[b])for b in ['w1','w2']])for q in read('visits.csv')]
  if src=='neowise':seq=[(float(q['mjd']),-2.5*np.log10([float(q['W1'])/309.54,float(q['W2'])/171.787]))for q in read('neowise.csv')]
  if src=='cryo':
   z=read('allsky_4band_p1bs_psd.csv')
   seq=[]
   for side in [0,1]:
    x=[q for q in z if int(float(q['mjd'])>55300)==side]
    seq.append((np.median([float(q['mjd'])for q in x]),[np.median([float(q[f'w{i}mpro'])for q in x])for i in range(1,5)]))
  if src=='Ks':
   q=read('fp_psc.csv')[0]
   seq=[(float(q['jdate'])-2400000.5,[float(q['k_m'])])]
  if src=='AllWISE':seq=[(55223.,[float(read('allwise_p3as_psd.csv')[0][f'w{i}mpro'])for i in range(1,5)])]
  if src=='ZTF':
   for q in read('measure.csv')+read('optical.csv'):
    if q.get('method','psf')!='psf':continue
    b=q.get('band','zi')[-1];color=['r','i']if b=='i'else ['g','r']
    val=mag(b,-1)-float(q.get('c',q.get('coeff')))*(mag(color[0],-1)-mag(color[1],-1))
    actual=float(q.get('mag',q.get('raw_zp')))
    out.append(dict(source=src,t=q.get('mjd',q.get('t')),band=b,amp=warm[-1],pred=val,obs=actual,delta=val-actual))
    assert abs(val-actual)<=.10
   continue
  for t,obs in seq:
   j=lookup(t)
   for k,y in enumerate(obs):
    b='Ks' if src=='Ks'else 'W'+str(k+1)
    pred=mag(b,j)
    out.append(dict(source=src,t=t,band=b,amp=warm[j],pred=pred,obs=y,delta=pred-y))
    if src!='AllWISE':assert abs(pred-y)<=[.05,.05,.10,.20][k]+.05*(src=='Ks'),out[-1]
 write('residuals.csv',out)
 lab=np.load('lab.npz');r=read('cert_spex.csv')
 for q in read('candidate.csv'):
  if q['detector']=='3':
   u=1e9*np.deg2rad(6.15/3600)**2
   r.append(dict(d='3',w=q['wavelength'],aperture=u*float(q['aperture']),epsf=u*float(q['epsf'])))
 assert len(r)==165
 data=[]
 for code,ix in [('Cent',1),('Allpix',3)]:
  for trim in [3,99]:
   for k,q in enumerate(r):
    d=q['d'];lam=float(q['w'])
    center=lab['center'+d][:,ix]
    n=abs(center-lam).argmin()
    w,R=np.array(sorted(lab[code+d][n].tolist())).T
    ok=abs(w-center[n])<trim*lab['center'+d][n,ix+1]
    w=w[ok]-center[n]+lam
    y=basis(w)@weight(w,np.maximum(0,R[ok]))
    model=y@[1,warm[-1],cold]
    obs=np.array([float(q['aperture']),float(q['epsf'])])
    ratio=np.maximum(model/obs,obs/model)
    data.append(dict(kind=code,trim=trim,n=k,d=d,w=lam,pred=model,ap=ratio[0],psf=ratio[1]))
    if trim==3 and code=='Cent':assert ratio.max()<1.25
 write('infrared.csv',data)
 energy=[]
 for t,x in zip(date,warm):
  val=[b*(T/4500)**4/(scale*planck(5000/T,T))for b,T in [(x,1000.),(cold,230.)]]
  energy.append(dict(mjd=t,amp=x,warm=val[0],cold=val[1],sum=sum(val)))
 write('energy.csv',energy)
 if __name__=='__main__':
  for s in sorted({r['source']for r in out}):print(s,max(abs(r['delta'])for r in out if r['source']==s))
  for code in ['Cent','Allpix']:
   for t in [3,99]:print(code,t,max(max(q['ap'],q['psf'])for q in data if q['kind']==code and q['trim']==t))
if __name__=='__main__':run()
