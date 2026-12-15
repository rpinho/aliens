"""Independent direct quadrature of a rounded, static witness. Does not call a fitter."""
from shared import *
from astropy.constants import R_sun,pc,h,c,k_B,sigma_sb,L_sun
from astropy.coordinates import SkyCoord
from astropy.time import Time
import astropy.units as u
def matched():
 target=read('catalogs/dr3.csv')[0]
 ra,dec=[float(target[k]) for k in ['ra','dec']]
 v=np.array([float(target[k]) for k in ['pmra','pmdec']])*.001
 out=[]
 for name,epoch in [('dr4',2017.5),('fp_psc',1999.96),('allwise_p3as_psd',2010.5),('catwise_2020',2015.5)]:
  stars=read('catalogs/'+name+'.csv')
  s=np.array([[float(o[k]) for k in ['ra','dec']] for o in stars])
  fac=3600*np.array([np.cos(np.deg2rad(dec)),1])
  r=np.linalg.norm((s-[ra,dec])*fac-v*(epoch-2016),axis=1)
  p=SkyCoord(*(np.array([ra,dec])+v*(epoch-2016)/fac)*u.deg)
  r2=SkyCoord(s[:,0]*u.deg,s[:,1]*u.deg).separation(p).arcsec
  assert max(abs(r-r2))<.0005
  assert r[0]<.3 and np.all(r[1:]>20)
  for j,d in enumerate(r):
   out.append(dict(catalog=name,id=stars[j].get('designation') or stars[j].get('source_name'),approx_epoch=epoch,sep=d,unpropagated=np.linalg.norm((s[j]-[ra,dec])*fac)))
 save('crossmatch.csv',out)
 assert len(read('catalogs/dr3.csv'))==len(read('catalogs/dr4.csv'))==1
 for k in ['dr4_nss_multiplicity','dr4_vari_yso','simbad']:assert read('catalogs/'+k+'.csv')==[]
def star():
 v=fits.getdata('inputs/ckp00_4500.fits')
 w=v['WAVELENGTH'].astype(float)*1e-4
 surf=v['g45'].astype(float)
 bol=np.trapezoid(surf,w*1e4)*1e-3
 assert abs(bol/(sigma_sb.value*4500**4)-1)<.001
 jy=surf*(w*1e4)**2/2.99792458e18*1e26
 return w,jy
A,C,D,E=26.8,14.4,1150.,.016
aw,surface=star()
scale=A/np.interp(5000/4500,aw,surface)
def cold(w):
 nu=c.value/(w*1.e-6)
 return np.pi*2*h.value*nu**3/c.value**2/np.expm1(h.value*nu/(k_B.value*D))*1.e29
coldscale=C/cold(5000/D)
gx,_,gy,*_=np.loadtxt('inputs/g23.csv',delimiter=',').T
def components(w):
 attenuation=10**(-.4*3.1*E*np.interp(w,gx,gy))
 return attenuation*np.interp(w,aw,surface)*scale,attenuation*cold(w)*coldscale
def response(w,r):
 assert (np.diff(w)>0).all()
 return np.array([np.trapezoid(x*r/w,w)/np.trapezoid(r/w,w)for x in components(w)])
def phys():
 distance=1000/float(read('catalogs/dr4.csv')[0]['parallax'])
 rad=distance*pc.value*np.sqrt(scale)
 lum=4*np.pi*rad**2*sigma_sb.value*4500**4/L_sun.value
 area=coldscale/scale
 ratio=area*(D/4500)**4
 assert abs(np.trapezoid(cold(np.geomspace(.1,1.e5,100000))[::-1],c.value/(np.geomspace(.1,1.e5,100000)[::-1]*1.e-6))*1.e-29/(sigma_sb.value*D**4)-1)<1.e-5
 print('d R L area Ldust/Lstar',distance,rad/R_sun.value,lum,area,ratio)
 save('physical.csv',[dict(distance=distance,R=rad/R_sun.value,L=lum,area_ratio=area,bolometric_fraction=ratio)])
def exposure():
 lab=np.load('inputs/lab.npz')
 t,d,p,w,a,f=spectra();assert len(w)==156
 output=[];check=[]
 for kind in ['Cent','Allpix']:
  for trim in [3,99]:
   z=[]
   for j,(di,lam) in enumerate(zip(d,w)):
    k=int(di)
    ci={'Cent':1,'Allpix':3}[kind]
    centers=lab[f'center{k}'][:,ci]
    i=min(range(68),key=lambda m:abs(centers[m]-lam))
    x,r=np.array(sorted(lab[f'{kind}{k}'][i].tolist())).T
    keep=abs(x-centers[i])<trim*lab[f'center{k}'][i,ci+1]
    x=x[keep]-centers[i]+lam;r=np.maximum(r[keep],0.)
    parts=response(x,r);flux=parts.sum()
    z.append(flux)
    if kind=='Cent'and trim==3:
     output.append(dict(mjd=t[j],d=k,w=lam,aperture=a[j],epsf=f[j],subchannel=i+1,star=parts[0],cool=parts[1],total=flux,ap_ratio=a[j]/flux,ps_ratio=f[j]/flux))
   z=np.array(z)
   ratios=np.maximum([a/z,f/z],[z/a,z/f])
   jan=abs(t-61069.66197)<.002
   assert sum(jan)==6 and ratios.max()<1.18
   check.append(dict(kind=kind,trim=trim,ap=max(ratios[0]),ps=max(ratios[1]),critical=ratios[:,jan].max(),paired=ratios[:,p==1].max()))
 save('cert_spex.csv',output)
 save('cert_metrics.csv',check)
def compare():
 v=fits.getdata('inputs/vega.fits')
 obs=[r for r in read('inputs/measure.csv')if r['method']=='psf']
 f=[]
 for k in ['g','r','Ks','W1','W2','W3','W4']:
  if k in ['g','r','Ks']:
   data=Table.read('inputs/'+k+'.xml',format='votable')
   w=np.array(data['Wavelength'])*1.e-4;r=np.array(data['Transmission'])
  else:w,r,_=np.loadtxt('inputs/'+k+'.txt').T
  parts=response(w,r)
  ref=np.interp(w*1.e4,v['WAVELENGTH'],v['FLUX'])*(w*1.e4)**2/2.99792458e18*1.e26
  Vega=np.trapezoid(ref*r/w,w)/np.trapezoid(r/w,w)
  zp=3.631e6 if k in ['g','r'] else Vega
  m=-2.5*np.log10(parts.sum()/zp)
  f.append([k,*parts,zp,m])
 m=np.array([r[-1]for r in f])
 gaia=read('catalogs/allwise_p3as_psd.csv')[0]
 data=np.array([float(q['raw_zp'])for q in obs]+[float(read('catalogs/fp_psc.csv')[0]['k_m'])]+[float(gaia[f'w{i}mpro'])for i in range(1,5)])
 m[:2]-=np.array([float(q['c'])for q in obs])*(m[0]-m[1])
 assert abs(m[:2]-data[:2]).max()<.07 and abs(m[-1]-data[-1])>.5
 save('cert_photo.csv',[dict(band=r[0],star=r[1],cool=r[2],zp=r[3],raw=r[4],prediction=m[i],actual=data[i],resid=m[i]-data[i])for i,r in enumerate(f)])
if __name__=='__main__':matched();phys();exposure();compare()
