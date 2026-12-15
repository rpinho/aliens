from times import *
from functools import lru_cache
@lru_cache
def grid_tess(key='PDCSAP_FLUX'):
 d=fits.getdata('tess15.fits');time=d['TIME']+2457000-t0
 ok=(d['QUALITY']==0)&(d[key]>0)
 f=d[key].astype(float)
 med=np.nanmedian(f[ok&(abs(time)>1.4375)&(abs(time)<3)])
 grid=np.arange(-.62,.621,.002)
 vals=np.array([-np.log(np.median(f[ok&(abs(time-q)<.012)])/med)for q in grid])
 return grid,vals
def tess(x,key='PDCSAP_FLUX'):
 return np.interp(np.clip(x,-.58,.58),*grid_tess(key))
def predict():
 out=[]
 for v in groups(load()):
  if v[0]['mid']<T-.62:continue
  t=np.array([r['mid']for r in v])-T
  for ep in [-.024,0,.024]:
   for shape in ['PDCSAP_FLUX','SAP_FLUX',18,21,24]:
    y=-np.log1p(-.011*model(t-ep,shape))if type(shape)==int else tess(t-ep,shape)
    X=np.column_stack([np.ones(len(t)),t])
    err=y-X@np.linalg.lstsq(X,y,rcond=None)[0]
    out.append(dict(cam=v[0]['camera'],d=ep,model=shape,mean=y.mean(),span=np.ptp(y),end=y[-1]-y[0],rms=y.std(),line_rms=err.std()))
 write('predicted.csv',out)
if __name__=='__main__':predict()
