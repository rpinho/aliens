from inject import *
import surface
from select_frames import choose
import contextlib,io
def read(fn):return list(csv.DictReader(open(fn)))
with contextlib.redirect_stdout(io.StringIO()):
 assert choose(json.load(open('all.json')))==json.load(open('selected.json'))
F=json.load(open('files.json'));assert len(F)==len(set(r['id']for r in F))==242
assert len(meta)==len(F)and len(days)==16 and len(all_dates('sq39'))==3
assert event.sum()==40 and list(col('id',int)[event&~flag[:,0]])==[61304775]
assert np.all(flag[event&(cam==cam0),0]) and np.max(D[event,0,2]/col('saturation')[event])>.92
assert np.min(abs(col('mid')[~event]-T))>1.1
assert np.array_equal(col('id',int),[r['id']for r in F])
assert np.all(np.diff(col('mid')[event])>0)
assert not np.any(col('wcs')[event]!=0)
assert np.all(col('gain')[event]==1)
assert len(set(r['source']for r in read('refs.csv'))&{ids})==0
assert np.all(abs(col('mid')*2-col('start')-col('end'))<1e-7)
# analytic trapezoid independent of sample grid
def integrated(x):
 h=21/48
 m=lambda t:np.maximum(t,0)**2
 return (m(x+h)-m(x+h-.18)-m(x-h+.18)+m(x-h))/.36
start=col('start')[event]-t0;end=col('end')[event]-t0
depth=(integrated(end-1367.8)-integrated(start-1367.8))/(end-start)
for bi,b in enumerate(BAND):
 j=(band[event]==b)&(cam[event]==cam0)
 assert abs(eventshape(b,21)[:,100].mean()-np.mean(depth[j]))<2e-4
assert np.sum((end>1367.3-21/48)&(start<1368.3+21/48))==36
assert abs(end.max()+21/48-1367.8237)<1e-4
assert np.isclose(project(np.array([.002,.004]),np.array([[.002,.004]])),1)
assert not passes(np.array([.03,0]),np.array([[.011,.011]]),.5)[0]
assert passes(np.array([0,.011]),np.array([[0,.011]]),.5)[0]
assert not passes(np.array([.1,.1]),np.array([[0,0]]),.5)[0]
e=np.full((1,2),-np.log1p(-.011))
assert passes(e,e,.5)[0]and not passes(-e,e,.5)[0]
# Alter only held-out images by an exact 1.1%, then globally scale every frame.
fold=(rank>0)&(rank%2==0)
for ap in apertures:
 n=apertures[ap]
 copy=D[:,:,n].copy()
 for method,est in [('frame',obtain),('night',obtain),('surface',surface.prediction),('color',surface.prediction)]:
  base=est(ap,method,fold)[0]
  D[:,:,n]=copy*1.23
  assert np.allclose(est(ap,method,fold)[0],base,atol=1e-8,equal_nan=True)
  D[event,0,n]*=.989
  new=est(ap,method,fold)[0]
  assert np.allclose(new[0]-base[0],e,atol=1e-8)
  assert np.allclose(new[1:],base[1:],atol=1e-8,equal_nan=True)
  D[:,:,n]=copy
for r in read('sensitivity.csv'):
 assert int(r['ntest'])>=4 and int(r['ntrain'])>=4
 for key in ['signal','noise','half','blue','bright','as_shallow']:
  a=float(r[key]);b=float(r[key+'_draws']);assert abs(a-b)<.035 and 0<=a<=1
 q=int(r['hours'])
 if q>0:assert float(r['period'])<1367.824+(q-21)/48
print('Verified',len(meta),'frames',sum(r['size']for r in F),'bytes,',len(days)-1,'TFN controls, all injection and coverage checks passed')
