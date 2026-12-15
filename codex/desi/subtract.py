"""Use local A-template neighbors as a data-driven foreground estimate at 7847."""
from stack import *
from astropy.io import fits
def run():
 ctrl=list(csv.DictReader(open('halo_controls.csv')))
 target=int(rows[-1]['target']);raw=Path('../raw');allvals=[]
 for r in rows:
  if r['hp']!='9048':continue
  e=r['exp'];matched={int(q['target']) for q in ctrl if q['exp']==e and q['match']=='1' and int(q['target'])!=target}
  xs={};pred={}
  for b in 'BRZ':
   with fits.open(next(raw.glob('cframe-'+b.lower()+'*'+e+'*'))) as h:
    f=h['FIBERMAP'].data;j,=np.where(f['TARGETID']==target)[0]
    keep=np.isin(f['TARGETID'],list(matched))
    assert sum(keep)==len(matched)
    w=h['WAVELENGTH'].data
    flux,iv,mask,res=[h[k].data for k in ['FLUX','IVAR','MASK','RESOLUTION']]
    y=Spec(w,flux[j],iv[j],mask[j],res[j],np.zeros_like(w))
    pred[b]=np.nanmedian(np.where((iv[keep]>0)&(mask[keep]==0),flux[keep],np.nan),axis=0)
    xs[b]=y
  p=7847.5
  vals=[]
  for k in ['Ha']+groups['Ha']:
   c=p*REST[k]/REST['Ha']
   b,= [b for b,x in xs.items() if x.w[0]+20<c<x.w[-1]-20]
   x=xs[b];template=pred[b]
   ok=(abs(x.w-c)<90)&(abs(x.w-c)>5)&(x.v>0)&np.isfinite(template)
   scale=np.nanmedian(x.f[ok])/np.nanmedian(template[ok])
   x.t=scale*np.nan_to_num(template)
   z=x.line(c)[2];vals.append(z)
   allvals.append(dict(exp=e,component=k,band=b,n=len(matched),scale=scale,nan_count=int(sum((abs(x.w-c)<20)&~np.isfinite(template))),after=z,before=x.line(c,False)[2]))
  print(e,round(vals[0],2),round(sum(vals[1:])/np.sqrt(6),2))
 writer('halo_subtract.csv',allvals)
if __name__=='__main__':run()
