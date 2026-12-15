from pathlib import Path
import csv,json
import numpy as np
from astropy.io import fits
from astropy.table import Table
from functools import lru_cache
def read(s):return list(csv.DictReader(open(s)))
def save(s,rows):
 with open(s,'w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:f'{v:.9g}' if isinstance(v,(float,np.floating))else v for k,v in r.items()})
def spectra():
 by={}
 for name,labels in [('object',['files']),('long_object',['longer','d6']),('candidate',['raw'])]:
  lst=sum([json.load(open('inputs/'+k+'.json')) for k in labels],[])
  for r in read('inputs/'+name+'.csv'):
   q=lst[int(r['frame'])]
   key=(q['release'],q['obs_id'],int(r['detector']))
   assert int(r['detector'])==int(q.get('d',6))
   assert abs(float(r['mjd'])-float(q['mjd']))<.002
   if key in by:
    assert name=='candidate'
    for k in ['mjd','wavelength','epsf','aperture']:assert abs(float(r[k])-float(by[key][k]))<1e-6
   by[key]=r
 out=[]
 for (rel,obs,d),r in by.items():
  match=by.get((rel,obs,d+3 if d<=3 else d-3))
  if match:assert abs(float(match['mjd'])-float(r['mjd']))*86400<1
  out.append([float(r['mjd']),d,bool(match),float(r['wavelength']),float(r['aperture']),float(r['epsf'])])
 s=np.array(sorted(out)).T
 assert s[2].sum()==110
 s[4:]*=1.e9*(6.15/206264.806247)**2
 return s
def bb(w,t):return np.asarray(w,dtype=float)**(-3)/np.expm1(14387.76877/np.asarray(w)/t)
@lru_cache
def band(k):
 if k.startswith('W'):
  w,r,_=np.loadtxt('inputs/'+k+'.txt').T
 else:
  data=Table.read('inputs/'+k+'.xml',format='votable')
  w=np.array(data['Wavelength'])*1e-4;r=np.array(data['Transmission'])
 assert (np.diff(w)>0).all()
 # For photon counting, counts proportional to integral Fnu dln(lambda)
 norm=np.trapezoid(r/w,w)
 return w,r/w/norm
def integrate(k,sed):
 w,r=band(k);return np.trapezoid(r*sed(w),w,axis=-1)
def vega(k):
 v=fits.getdata('inputs/vega.fits')
 def flux(w):
  ang=w*1.e4
  return np.interp(ang,v['WAVELENGTH'],v['FLUX'])*ang**2/2.99792458e18*1.e26
 return integrate(k,flux)
def seds(T,e=0):
 T=np.array(T)[:,None];x,_,k,*_=np.loadtxt('inputs/g23.csv',delimiter=',').T
 # scale each component by flux near its peak before any foreground attenuation
 return lambda w:bb(w,T)/bb(5000/T,T)*np.exp(-.4*np.log(10)*3.1*e*np.interp(w,x,k))
def solve(A,y):return np.linalg.solve(A,y)
def ztf(obs,f):
 mag=-2.5*np.log10(f/3.631e6)
 return mag-(mag[0]-mag[1])*np.array([float(q['c']) for q in obs])
def ztf_inverse(obs):
 m=np.array([float(q['raw_zp']) for q in obs]);c=np.array([float(q['c']) for q in obs])
 return 3.631e6*10**(-.4*(m+c*(m[0]-m[1])/(1-c[0]+c[1])))
def bound(m,sigma):
 # Each row: (x0, x1, x2, y0, y1, y2), increasing log wavelength, positive flux
 a,b,c,u,v,w=m
 assert (a<b).all() and (b<c).all()
 t=(c-b)/(c-a)
 return np.log(v)-t*np.log(u)-(1-t)*np.log(w)-(b-a)*(c-b)/(2*sigma**2)
def fit1(k,b,y,factor):
 # feasible range for one nonnegative line amplitude in additive detector model y~b+a*k
 if not np.all(k>0):raise ValueError('invalid response')
 lo=np.maximum(0,((y/factor-b)/k).max(-1))
 hi=((y*factor-b)/k).min(-1)
 return lo,hi
