from motion import read,dump
import numpy as np
from astropy.io import fits
from astropy.table import Table
def calc():
 wave,_,ext,*_=np.loadtxt('g23.csv',delimiter=',').T
 s=fits.getdata('ckp00_4500.fits',1);a=s['WAVELENGTH'].astype(float)
 y=s['g45']*a*a;phot=y/np.interp(1.e4*5000/4500,a,y)*26.8
 v=fits.getdata('vega.fits',1)
 b=np.array([float(q['mjd'])for q in read('candidate_history')])
 A=np.round([float(q['amp'])for q in read('candidate_history')],5)
 assert len(A)==25 and abs(b[A.argmin()]-55589.715)<.01
 out=[];z=[]
 for key in ('W1','W2','Ks'):
  if key=='Ks':
   tab=Table.read('Ks.xml',format='votable');x=np.array(tab['Wavelength'])/1e4;r=np.array(tab['Transmission'])
  else:x,r,_=np.loadtxt(key+'.txt').T
  response=r/x
  def flux(t):
   return np.trapezoid(response*t,x)/np.trapezoid(response,x)
  def thermal(T):
   norm=5000/T
   return (norm/x)**3*np.expm1(14387.768775/(T*norm))/np.expm1(14387.768775/(T*x))
  h=10**(-.4*.016*3.1*np.interp(x,wave,ext))
  star=flux(np.interp(x*1e4,a,phot)*h);hot=flux(thermal(1000)*h);cold=flux(thermal(230)*h)*9.13803
  zero=flux(np.interp(x*1e4,v['WAVELENGTH'],v['FLUX'])*(x*1e4)**2/2.99792458e18*1.e26)
  fixed=hot*A.min();total=star+hot*A+cold;extra=hot*(A-A.min())
  assert np.max(abs(star+cold+extra+fixed-total))<1.e-10
  for j,t in enumerate(b):
   prediction=-2.5*np.log10(total[j]/zero)
   out.append(dict(band=key,t=t,star=star,cold=cold,fixed=fixed,extra=extra[j],allflux=total[j],mag=prediction,extra_fraction=extra[j]/total[j],nonstar=1-star/total[j]))
   prior=[q for q in read('residuals')if q['band']==key and q['source']!='AllWISE' and abs(float(q['t'])-t)<5]
   for q in prior:assert abs(float(q['pred'])-prediction)<1.e-6
  if key=='W2':
   for t in [55223.2,55589.7]+[float(q['mjd'])for q in read('motioncheck/neowise')]:
    j=np.argmin(abs(t-b));assert abs(t-b[j])<5
    z.append(dict(mjd=t,f=extra[j]/total[j]))
 dump('mix',out);dump('motioncheck/mixed',z)
if __name__=='__main__':calc()
