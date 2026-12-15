"""Make a compact local data pack, including real native-resolution sky and control spectra."""
from astropy.io import fits
from get import *
import numpy as np
from scipy.sparse import dia_matrix
rows=list(csv.DictReader(open('targets.csv')))
def matrix(R):
 k=len(R)//2
 return dia_matrix((R,np.arange(k,-k-1,-1)),shape=(R.shape[-1],)*2).tocsr()
def model(hp):
 r=next(r for r in rows if r['hp']==hp)
 with fits.open(next(raw.glob('redrock*'+hp+'.fits'))) as h:
  def getrow(k):return h[k].data[h[k].data['TARGETID']==int(r['target'])][0]
  f=getrow('FIBERMAP');rr=getrow('REDSHIFTS')
  assert rr['Z']==float(r['redshift'])
  m={k:f[k] for k in ['TARGETID','BRICKNAME','BRICK_OBJID','MORPHTYPE','MASKBITS','REF_ID','COADD_NUMEXP','SHAPE_R']+[j+'_'+b for j in ('FLUX','FLUX_IVAR','FIBERTOTFLUX') for b in 'GRZ']}
  m.update({k:rr[k] for k in ['SUBTYPE','Z','ZWARN','DELTACHI2']})
  t=fits.open(raw/f"rrtemplate-star-{rr['SUBTYPE']}.fits")[0]
  w=t.header['CRVAL1']+np.arange(t.data.shape[1])*t.header['CDELT1']
  y=rr['COEFF'][:5]@t.data.astype(float)
  return m,lambda x:np.interp(x/(1+rr['Z']),w,y)
def writer(fn,rows):
 with open(fn,'w') as f:
  wr=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');wr.writeheader();wr.writerows(rows)
if __name__=='__main__':
 data={};meta=[];infos=[]
 for hp in dict.fromkeys(r['hp'] for r in rows):
  m,fn=model(hp);meta.append(m)
  h=np.load(raw/f'coadd{hp}.npz')
  for b in 'BRZ':
   for k in h.files:
    if k.startswith(b+'_'):data[hp+k]=h[k]
   w=h[b+'_WAVELENGTH'];p=fn(w)
   data[hp+b+'_TEMPLATE']=p
   print(hp,b,np.nanmedian(h[b+'_FLUX']),np.nanmedian(p),flush=True)
 for r in rows:
  e=r['exp'];t=int(r['target']);l=float(r['line'])
  with fits.open(next(raw.glob('cframe-'+r['cam']+'*'+e+'*'))) as h, fits.open(next(raw.glob('sky-*'+e+'*'))) as g:
   f=h['FIBERMAP'].data
   i,=np.where(f['TARGETID']==t)[0];assert f['FIBER'][i]==int(r['fiber'])
   w=h['WAVELENGTH'].data;assert np.allclose(w,g['WAVELENGTH'].data,rtol=0,atol=0.0005)
   j=np.argmin(abs(w-l));s=slice(j-126,j+127)
   ns=np.where((f['FIBERSTATUS']==0)&np.isin(f['OBJTYPE'],['TGT','SKY']))[0]
   for k in ['TARGETID','FIBER','OBJTYPE','TARGET_RA','TARGET_DEC','FLUX_Z','MASKBITS']:
    data[e+k]=np.asarray(f[k][ns])
   for k in ['FLUX','IVAR','MASK']:
    data[e+k]=h[k].data[ns,s]
   data[e+'WAVE']=w[s];data[e+'R']=h['RESOLUTION'].data[ns,:,s]
   data[e+'SKY']=g['SKY'].data[i,s];data[e+'CHI']=h['CHI2PIX'].data[i,s]
   infos.append(dict(exp=e,target=t,helio=h[0].header['HELIOCOR'],w_topo=l/h[0].header['HELIOCOR'],f_ra=f['FIBER_RA'][i],f_dec=f['FIBER_DEC'][i],t_sec=f['EXPTIME'][i]))
 writer('catalog.csv',meta);writer('visits.csv',infos)
 np.savez_compressed('../pack.npz',**data)
