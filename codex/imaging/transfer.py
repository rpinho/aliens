"""Scale test for an off-center line emitter inside the nominal fiber. No PSF inference."""
from audit import *
from scipy.signal import fftconvolve
p=.03
x,y=np.meshgrid(np.arange(-220,221)*p,np.arange(-220,221)*p)
ring=(x*x+y*y)
circle=(ring<=.75**2).astype(float)
def throughput(fwhm,beta):
 if beta==0:profile=np.exp(-ring*4*np.log(2)/fwhm**2)
 else:profile=(1+ring*(2**(1/beta)-1)*4/fwhm**2)**(-beta)
 enc=fftconvolve(circle,profile/profile.sum(),mode='same')
 return enc,enc[220,220]
def galaxy(q,shift):
 d=float(q['sep']);scale=1-shift/d
 a=x-float(q['east'])*scale;b=y-float(q['north'])*scale
 e1=float(q['e1']);e2=float(q['e2']);theta=np.arctan2(e2,e1)/2
 ba=(1-np.hypot(e1,e2))/(1+np.hypot(e1,e2))
 r=np.hypot((a*np.cos(theta)-b*np.sin(theta))/ba,a*np.sin(theta)+b*np.cos(theta))
 shape=np.exp(-r*1.67835/float(q['radius']))
 return shape/shape.sum()
def run():
 tab=[]
 for l,peak,lineflux in [('8012.0',8011.65,2.61228),('8378.4',8378.05,3.06370)]:
  src=[q for q in table('sources10') if q['line']==l and float(q['sep'])<3.]
  z=peak/5008.24-1
  cat=(float(src[0]['fibertotflux_z'])-float(src[0]['fiberflux_z']))/float(src[0]['fiberflux_z'])*float(src[0]['flux_z'])
  # Per nanomaggy of flat f_nu, in 10^-17 cgs per Angstrom
  f_lambda=3.631e-29*2.99792458e18/peak**2*1e17
  for seeing,beta in ((1.,0.),(1.,3.5),(1.2,3.5),(1.2,2.5),(1.4,2.5)):
   T,t0=throughput(seeing,beta)
   for shift in (0.,.3):
    total=0.
    for q in src[1:]:
     rel=np.sum(T*galaxy(q,shift))/t0
     flux=rel*float(q['flux_z']);total+=flux
     tab.append(dict(line=l,obj=q['obj'],seeing=seeing,beta=beta,toward=shift,rel=rel,cont=flux,catalog_all=cat,ew=lineflux/(flux*f_lambda*(1+z))))
    tab.append(dict(line=l,obj='sum',seeing=seeing,beta=beta,toward=shift,rel='',cont=total,catalog_all=cat,ew=lineflux/(total*f_lambda*(1+z))))
 save('throughput',tab)
if __name__=='__main__':run()
