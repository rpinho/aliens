from calibrate import *
from astropy.table import Table
def phot():
 f=fits.getdata('ckp00_4500.fits',1)
 x=f['WAVELENGTH'].astype(float)*1.e-4
 star=f['g45'].astype(float)*x**2
 star=star*26.8/np.interp(5000/4500,x,star)
 gx,_,law,*_=np.loadtxt('g23.csv',delimiter=',').T
 def bb(w):return w**(-3)/np.expm1(14387.76877503934/w/1150)
 out={}
 for b in ['g','r','i']:
  p=Table.read('pass/'+b+'.xml',format='votable')
  w=np.asarray(p['Wavelength'])*1e-4
  wt=np.asarray(p['Transmission'])/w*(np.gradient(w)*np.r_[.5,np.ones(len(w)-2),.5])
  wt/=wt.sum()
  ext=10**(-.4*.016*3.1*np.interp(w,gx,law))
  a=np.interp(w,x,star);d=14.4*bb(w)/bb(5000/1150.)
  out[b]=-2.5*np.log10((ext*(a+d)@wt)/3631000)
  if b!='i':
   q=next(r for r in read('cert_photo.csv')if r['band']==b)
   assert abs(float(q['raw'])-out[b])<1e-6,(out[b],q)
 return out
def checks():
 a=controls()
 t=phot()
 print('optical',t,flush=True)
 z=[measure(c,a,True)for c in catalogs]
 test=[]
 for j,c in enumerate(catalogs):
  rng=np.random.default_rng(907+j)
  for method,r in [('psf',0),('ap',1)]:
   y=np.array([row[r]for row in z])
   y=y[:,np.isfinite(y).all(axis=0)]
   u=y[j]-np.median(np.delete(y,j,axis=0),axis=0)
   assert len(u)>=10
   sample=u[1::2]-np.median(u[::2]);b=rng.choice(sample,8192)
   q=dict(method=method,j=j,n=len(u),hold=len(sample),maxabs=np.max(abs(sample)),false=np.mean(abs(b)>.4),fade=np.mean((b+.8)>.4),bright=np.mean((b-.8)<-.4),scrambled=np.mean(abs(b-rng.permutation(b))>.4))
   test.append(dict(**q,gate=int(q['false']<.01 and q['scrambled']<.01 and min(q['fade'],q['bright'])>.90)))
 write('controls.csv',test)
def run():
 checks()
 rows=[];t=phot();out=read('controls.csv')
 for j,c in enumerate(catalogs):
  if not all(int(r['gate'])for r in out if int(r['j'])==j):continue
  m,a,sep,err,peak,coeff,zp=measure(c,read('target_reference.csv'),True)
  assert np.isfinite(m[0]+a[0])and peak[0]<.9 and sep[0]<1.5
  v=t['i']-coeff*(t['r']-t['i'])
  rows.append(dict(j=j,mjd=c['t']+15/86400,mag=m[0],ap=a[0],sep=sep[0],err=float(err[0]),zp=zp,peak=peak[0],coeff=coeff,model=v,delta=v-m[0],delta_ap=v-a[0],no_color_delta=t['i']-m[0]))
 write('optical.csv',rows)
if __name__=='__main__':run()
