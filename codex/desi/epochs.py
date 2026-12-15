from stack import *
from astropy.io import fits
raw=Path('../raw')
def run():
 vals=[];alias=[];p={}
 for r in rows:
  if r['cam']!='z':
   e=r['exp'];b='B'
   with fits.open(next(raw.glob('cframe-b*'+e+'*'))) as h:
    j,=np.where(h['FIBERMAP'].data['TARGETID']==int(r['target']))[0]
    for k in ['FLUX','IVAR','MASK','RESOLUTION']:p[e+b+('R' if k=='RESOLUTION' else k)]=h[k].data[j]
   continue
  hp=r['hp'];e=r['exp'];t=int(r['target']);l=float(r['line'])
  peak=stats(coadd(hp,'Z'),l)['best']
  m='Ha' if hp=='9048' else 'O3'
  xs={}
  for b in ('BRZ' if hp=='9048' else 'RZ'):
   fn=next(raw.glob('cframe-'+b.lower()+'*'+e+'*'))
   with fits.open(fn) as h:
    f=h['FIBERMAP'].data
    j,=np.where(f['TARGETID']==t)[0]
    assert f['FIBERSTATUS'][j]==0
    w=h['WAVELENGTH'].data
    a=[h[k].data[j] for k in ['FLUX','IVAR','MASK','RESOLUTION']]
    xs[b]=Spec(w,*a,D[hp+b+'_TEMPLATE'])
    p[e+b+'FLUX']=a[0];p[e+b+'IVAR']=a[1];p[e+b+'MASK']=a[2];p[e+b+'R']=a[3]
    if hp=='18027' and b=='Z':
     with fits.open(next(raw.glob('sky-z*'+e+'*'))) as g:
      for c in (8012.,8400.,8416.8):
       k=abs(w-c)<2.2
       alias.append(dict(exp=e,wave=c,snr=xs[b].line(c)[2],max_chi2pix=max(h['CHI2PIX'].data[j,k]),max_sky=max(g[0].data[j,k]),median_sky=np.median(g[0].data[j])))
 writer('alias.csv',alias)
 np.savez_compressed('epochs.npz',**p)
if __name__=='__main__':run()
