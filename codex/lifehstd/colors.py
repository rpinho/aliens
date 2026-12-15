from pathlib import Path
import numpy as np, csv, re
from astropy.io import fits
from astropy.table import Table

def read(path):
 with open(path)as f:return list(csv.DictReader(f))
def write(path,rows):
 with open(path,'w')as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
  w.writeheader()
  for r in rows:w.writerow({k:f'{v:.9g}'if isinstance(v,(float,np.floating))else v for k,v in r.items()})
def attr(name,field):
 return float(re.search(f'<PARAM name="{field}" value="([^"]+)',Path(f'raw/{name}.xml').read_text())[1])
def weight(name,w):
 p=Table.read('raw/'+name+'.xml',format='votable')
 a=attr(name,'DetectorType')
 assert a==(0 if name.startswith('W')else 1)
 b=np.interp(w,np.array(p['Wavelength'])*1.e-4,p['Transmission'],left=0.,right=0.)
 # Inputs Fnu at each wavelength. Energy response proportional to Fnu/lambda^2
 # and photon response proportional to Fnu/lambda.
 b*=w**(a-2)
 return b/b.sum()
def model():
 W=np.arange(.3,5.6001,.001)
 spectra=[];names=[]
 for p in sorted(Path('raw').glob('ck*.fits')):
  z=fits.getdata(p,1)
  for g in ['g20','g35','g45','g50']:
   v=np.interp(W,z['WAVELENGTH'].astype(float)*1.e-4,z[g])*W**2
   if v.min()<=0:continue
   spectra.append(v);names.append(p.stem+'_'+g)
 spectra=np.array(spectra)
 bands=['Gbp','Grp','J','H','Ks','W1','W2']
 response=np.array([weight(name,W)for name in bands])
 vz=fits.getdata('raw/vega.fits',1)
 vega=np.interp(W,vz['WAVELENGTH']*1.e-4,vz['FLUX'])*W**2
 zero=response@vega
 bb=W**-3/np.expm1(14387.76877/W/4500)
 ww,_,law,*_=np.loadtxt('g23.csv',delimiter=',').T
 red=3.1*np.interp(W,ww,law)
 E=np.arange(17)*.025;dim=10**(-.4*E[:,None]*red)
 mag=np.stack([-2.5*np.log10(spectra@(dim*wt).T/f0)for wt,f0 in zip(response,zero)],axis=-1)
 colors=mag[:,:,[0,2,3,5]]-mag[:,:,[1,3,4,6]]
 assert np.allclose(-2.5*np.log10((response@vega)/zero),0)
 return W,spectra,names,response,zero,bb,E,dim,colors

def transfer(data,wave,ref):
 W,spectra,names,response,zero,bb,E,dim,colors=ref
 j,h,k,w1,w2,bprp=data
 scores=np.sum(((colors-[bprp,j-h,h-k,w1-w2])/[.06,.05,.05,.05])**2,axis=2)
 m,e=np.unravel_index(np.argmin(scores),scores.shape)
 r=np.array([4,6]);mag=10**(-.4*np.array([k,w2]))
 def estimates(continuum):
  scales=mag*zero[r]/(response[r]@continuum)
  centers=wave[:,:,None]*(1+np.linspace(-.5,.5,21)/np.array([41.,130.])[:,None])
  fnu=np.mean(np.interp(centers,W,continuum),axis=2)
  return (fnu[:,0]/fnu[:,1])*(scales[0]/scales[1])
 q=np.array([attr(b,'ZeroPoint')for b in ['H','Ks','W1','W2']])*10**(-.4*np.array([h,k,w1,w2]))
 wl=np.array([attr(b,'WavelengthRef')for b in ['H','Ks','W1','W2']])*1.e-4
 slope=np.log(q[1::2]/q[::2])/np.log(wl[1::2]/wl[::2])
 pred=q[1::2]*(wave/wl[1::2])**slope
 return dict(template=names[m],ebv=E[e],loss=scores[m,e]),dict(CK=estimates(spectra[m]*dim[e]),Planck=estimates(bb),slope=pred[:,0]/pred[:,1])
