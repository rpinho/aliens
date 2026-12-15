from match import *
from astropy.coordinates import SkyCoord
from astropy import units as u
from astropy.time import Time
from scipy.stats import binom
from collections import defaultdict

def interval(x):
 n=len(x)
 j=max(0,int(binom.ppf(.005,n,.5))-1)
 y=np.sort(x)
 return dict(n=n,coverage=1-2*binom.cdf(j,n,.5),median=np.exp(np.median(x)),lo=np.exp(y[j]),hi=np.exp(y[-j-1]))
def astrometry():
 gaia={r['source_id']:r for p in ['larger.csv','validation_gaia.csv']for r in read(p)}
 rows=read('anchors.csv')
 assert len(set(q['source']for q in rows))==len(rows)==235
 a,b,c,d=np.array([[float(gaia[q['source']][key]) for key in ['ra','dec','pmra','pmdec']]for q in rows]).T
 g=SkyCoord(ra=a*u.deg,dec=b*u.deg,pm_ra_cosdec=c*u.mas/u.yr,pm_dec=d*u.mas/u.yr,obstime=Time(2016.,format='jyear'),distance=np.full(len(a),500.)*u.pc,radial_velocity=np.zeros(len(a))*u.km/u.s)
 out=[]
 for tab,date,label,col in [('twomass',2000.,'psc','sep1'),('allwise',2010.5,'wise','sep2')]:
  t=read('raw/'+tab+'.csv')
  a,b=np.array([coord(q)for q in t]).T
  sky=SkyCoord(a*u.deg,b*u.deg)
  pos=g.apply_space_motion(new_obstime=Time(date,format='jyear'))
  ix,sep,_=pos.match_to_catalog_sky(sky)
  assert all(q[label]==t[j]['designation']for j,q in zip(ix,rows))
  assert np.max(sep.arcsec)<=1.5
  err=np.max(abs(np.array([float(q[col])for q in rows])-sep.arcsec))
  assert err<.0002
  out.append(dict(table=tab,N=len(ix),worst_sep=max(sep.arcsec),worst_difference_arcsec=err))
 write('proper.csv',out)
def stress():
 lib=model();W,spectra,names,response,zero,bb,E,dim,colors=lib
 check={(q['star'],q['method'],q['science']):q for q in read('stars.csv')}
 groups=defaultdict(list)
 for k,site,data,seen,frames in controls():
  tags=[frames]
  if site=='local' and all(j in seen and float(seen[j]['peak_snr'])>15 for j in [2,6]):tags+=[[2,6],[1,2,3,5,6,7]]
  for js in tags:
   def flux(name):return np.array([float(seen[q][name])for q in js]).reshape(2,-1)
   wave=flux('wavelength')
   if len(js)==4 and not int(check[k,'aperture','CK']['near']):continue
   typ={2:'center',4:'wings',6:'three'}[len(js)]
   j,h,ks,w1,w2,c=data
   # Independent magnitude-space transfer. SVO nominal fluxes H, Ks, W1, W2.
   mags=np.array([h,ks,w1,w2])-2.5*np.log10([1024.,666.8,309.54,171.787])
   dx=np.log10(wave/np.array([2.159,4.6028])[:,None])
   slope=(mags[1::2]-mags[::2])/np.log10([2.159/1.662,4.6028/3.3526])
   rat=10**(-.4*np.diff(mags[1::2,None]+slope[:,None]*dx,axis=0)[0])
   fit,p=transfer(data,wave.T,lib)
   assert np.allclose(1/rat,p['slope'],rtol=1e-8),(rat,p['slope'],np.array([attr(b,'WavelengthRef')for b in ['H','Ks','W1','W2']]))
   loss=np.sum(((colors-[c,j-h,h-ks,w1-w2])/[.06,.05,.05,.05])**2,axis=2)
   i,e=np.where(loss<=loss.min()+4.)
   pool=spectra[i]*dim[e]
   den=(pool@response[[4,6]].T)/zero[[4,6]]
   limits=[]
   for z,R in zip(wave,[41.,130.]):
    x=z[:,None]*(1+np.linspace(-.5,.5,21)/R)
    a=np.searchsorted(W,x)
    f=(x-W[a-1])/(W[a]-W[a-1])
    limits.append(np.mean(pool[:,a]*f+pool[:,a-1]*(1-f),axis=-1))
   pred=limits[0]/limits[1]*(den[:,1]/den[:,0])[:,None]*10**(-.4*(ks-w2))
   for meth in ['aperture','epsf']:
    v=flux(meth);ratio=v[0]/v[1]
    for key,arr in p.items():
     loggain=np.mean(np.log(arr/ratio))
     if len(js)==4:assert abs(loggain-float(check[k,meth,key]['ln_gain']))<1e-7
     groups[site,typ,meth,key].append(loggain)
    a=np.mean(np.log(pred/ratio),axis=1)
    groups[site,typ,meth,'CKlo'].append(a.min())
    groups[site,typ,meth,'CKhi'].append(a.max())
    assert np.min(a)-1e-7<=np.mean(np.log(p['CK']/ratio))<=np.max(a)+1e-7
 out=[dict(site=f,tag=t,method=m,method2=g,**interval(x))for(f,t,m,g),x in sorted(groups.items())]
 write('exact.csv',out)
if __name__=='__main__':astrometry();stress()
