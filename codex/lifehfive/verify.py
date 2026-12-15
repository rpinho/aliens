from joint import *
from optical import phot
from astropy.io import fits
def independent():
 ref=phot()
 table=fits.getdata('ckp00_4500.fits',1)
 wave=table['WAVELENGTH'].astype(float)/1.e4
 spec=table['g45']*wave**2
 def scalar(u):return u**(-3)/np.expm1(14387.76877503934/u/1150)
 for name in ['g','r','i']:
  p=Table.read('pass/'+name+'.xml',format='votable')
  w=np.array(p['Wavelength'])/1.e4
  a=np.array(p['Transmission'])/w
  flux=26.8*np.interp(w,wave,spec)/np.interp(5000/4500,wave,spec)+14.4*scalar(w)/scalar(5000/1150.)
  mag=-2.5*np.log10(np.trapezoid(flux*a*np.exp(-.016*ext(w)[1]),w)/np.trapezoid(a,w)/3.631e6)
  assert abs(mag-ref[name])<1e-10
 for q in read('optical.csv'):
  color=float(q['coeff'])
  flux=10**(-.4*ref['i'])*(10**(-.4*ref['i'])/10**(-.4*ref['r']))**color
  assert abs(-2.5*np.log10(flux)-float(q['model']))<1.e-7
def principal():
 for r in read('joint.csv'):
  if r['drop']=='1':
   assert r['feasible']=='yes'
   continue
  q=[v for v in read('individual.csv')if r['method']==v['meth']and float(r['factor'])==float(v['fac'])and v['j']=='4'][0]
  if r['variant']=='psf':
   assert (r['feasible']=='yes')==(int(q['ok10'if float(r['tol'])==.1 else 'ok25'])>0)
   if r['feasible']=='no':assert float(q['mag_lo'])-float(q['mag'])>float(r['tol'])
 independent()
if __name__=='__main__':principal()
