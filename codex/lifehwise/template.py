import numpy as np,csv
from astropy.io import fits
from astropy.table import Table
from functools import lru_cache
def read(path):
 with open(path)as f:return list(csv.DictReader(f))
def write(path,items):
 with open(path,'w')as f:
  w=csv.DictWriter(f,fieldnames=list(items[0]),lineterminator='\n');w.writeheader()
  for a in items:w.writerow({k:f'{v:.12g}'if isinstance(v,(float,np.floating))else v for k,v in a.items()})
v=fits.getdata('vega.fits',1)
star=fits.getdata('ckp00_4500.fits',1)
wave=star['WAVELENGTH'].astype(float)/10000
surf=star['g45']*wave**2
scale=26.8/np.interp(5000/4500,wave,surf)
ww,_,law,*_=np.loadtxt('g23.csv',delimiter=',').T
temps=np.r_[np.arange(100,501,10),np.arange(600,1601,10)]
def bb(w,t):return w**(-3)/np.expm1(14387.76877503934/w/t)
def curves(w):
 y=scale*np.interp(w,wave,surf)
 dust=bb(w,temps[:,None])/bb(5000/temps,temps)[:,None]
 atten=10**(-.4*.016*3.1*np.interp(w,ww,law))
 return np.vstack([y,dust])*atten
def integrate(x,response):
 weight=response/x
 avg=lambda y:np.trapezoid(y*weight,x,axis=-1)/np.trapezoid(weight,x)
 ref=np.interp(x*1.e4,v['WAVELENGTH'],v['FLUX'])*(x*1.e4)**2/2.99792458e18*1e26
 return avg(curves(x)),avg(ref)
@lru_cache
def filters():
 z={};zero={}
 for n in ['g','r','i','Ks','W1','W2','W3','W4']:
  if n[0]=='W':x,r,_=np.loadtxt(n+'.txt').T
  else:
   a=Table.read('pass/'+n+'.xml',format='votable')
   x=np.asarray(a['Wavelength'])*.0001;r=np.asarray(a['Transmission'])
  z[n],zero[n]=integrate(x,r)
  if n in ['g','r','i']:zero[n]=3.631e6
 return z,zero
def temp_index(t):return np.where(temps==t)[0][0]+1
@lru_cache
def infrared():
 lab=np.load('lab.npz');a=read('cert_spex.csv')
 for r in read('candidate.csv'):
  if r['detector']!='3':continue
  conv=1.e9*(6.15/206264.806247)**2
  a.append(dict(d='3',w=r['wavelength'],mjd=r['mjd'],aperture=float(r['aperture'])*conv,epsf=float(r['epsf'])*conv))
 assert len(a)==165
 data=[]
 for r in a:
  d=r['d'];lam=float(r['w'])
  tab=lab['center'+d]
  j=np.argmin(abs(tab[:,1]-lam));mid,width=tab[j,1:3]
  x,b=lab['Cent'+d][j].T
  ix=np.argsort(x);ix=ix[abs(x[ix]-mid)<3*width]
  val,_=integrate(x[ix]-mid+lam,np.clip(b[ix],0,None))
  data.append(val)
  if 'total'in r:
   assert abs(float(r['total'])-(val[0]+14.4*val[temp_index(1150)]))<.00001
 meas=np.array([[float(r[k])for r in a]for k in ['aperture','epsf']])
 return np.array(data),meas
def optical(twarm,tcold,s,a,b):
 z,_=filters();i=temp_index(twarm);j=temp_index(tcold)
 mag={k:-2.5*np.log10((z[k][0]*s+z[k][i]*a+z[k][j]*b)/3.631e6)for k in ['g','r','i']}
 result=[]
 for q in read('measure.csv'):
  if q['method']=='psf':result.append(mag[q['band'][1]]-float(q['c'])*(mag['g']-mag['r'])-float(q['raw_zp']))
 for q in read('optical.csv'):result.append(mag['i']-float(q['coeff'])*(mag['r']-mag['i'])-float(q['mag']))
 return np.array(result)
if __name__=='__main__':
 z,zero=filters()
 for r in read('cert_photo.csv'):
  k=r['band'];assert abs(zero[k]/float(r['zp'])-1)<1.e-6 and abs(z[k][0]/float(r['star'])-1)<1.e-6
 print(infrared()[0].shape,zero,flush=True);print(optical(1150,200,1.,14.4,0.))
