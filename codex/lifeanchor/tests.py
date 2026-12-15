from trials import *
from physical import curves
from times import groups as clustered,load
from download import pick
from early import select
from itertools import product
import contextlib,io
assert len(sid)==388 and not sum(sid.astype(np.int64)%128)and sum(parity)==195
assert len(set(col('id',int)))==822 and len(visit)==822
assert len(np.unique(visit[old]))==13
assert np.all(col('wcs')[~old]==4) and not np.any(good[~old])
assert sum(good[event&old,0])==48
assert np.all(np.diff(mid[event&old])>0)
assert len(read('b2.csv'))==37
with contextlib.redirect_stdout(io.StringIO()):
 a=pick()
 assert select(json.load(open('prior.json')))==json.load(open('maui.json'))
assert np.array_equal([s['id']for s in a],col('id',int)[~old])
assert np.max(abs(mid[~old]-np.array([s['mid']for s in a])))<.05/86400
assert len(read('astrometry.csv'))==480*6
assert len(set(s['id']for s in read('astrometry.csv') if int(s['accepted']) and int(s['fold'])>=2))==467
for name in ['manifest.json','earlymanifest.json','sci.json','sci16.json']:
 j=json.load(open(name))
 assert all('sha'in r for r in j)
# Verify independent strict Kepler extraction against raw public Q8.
k=np.load('kepler.npz')
f=fits.getdata('q8.fits')
for key,colname in [('pdc','PDCSAP_FLUX'),('sap','SAP_FLUX')]:
 q=f['TIME']+2454833-t0
 ok=np.isfinite(q)
 assert np.allclose(q[ok],k['t'][k['part']==8])
 assert np.allclose(f[colname][ok],k[key][k['part']==8],equal_nan=True)
for p in [.107,.111,.115]:
 # Exact uniform-star circular intersection area.
 z=np.linspace(0,1.2,201)
 area=np.where(z<1,p*p,0.)
 use=abs(z-1)<p;v=z[use]
 area[use]=(np.arccos((v*v+1-p*p)/(2*v))+p*p*np.arccos((v*v+p*p-1)/(2*p*v))-.5*np.sqrt((-v+p+1)*(v+p-1)*(v-p+1)*(v+p+1)))/np.pi
 assert np.max(abs(area-curves(z,p,0)))<2.e-5
 assert np.max(abs(curves(z,p,.9)-curves(z,p,.9,256)))<4.e-5
assert len(read('physical.csv'))==252 and min(float(q['minrise'])for q in read('physical.csv'))>.0033
# Fitting the real exposure-level injections after extraction must agree with adding the known scale.
F=np.load('corrected.npz')
for key in F.files:
 y=F[key]
 oldmode=key.split('_')[0]in apps
 keys=groups(y,oldmode)['2016' if oldmode else '2025']
 for name in ['21','PDC']:
  z=[center_predict(k,name)for k in keys]
  scores,amp=score(y,keys,z)
  for scale,h in product([1,-1,.5],[0,24,48]):
   inj=y.copy()
   for k,zz in zip(keys,z):inj[k]+=zz[:,h,None]*scale
   alt=score(inj,keys,z)[0]
   assert np.allclose(scores[:,h]+scale,alt[:,h],atol=1e-6,equal_nan=True)
  zz=np.concatenate([v[:,24]for v in z])
  vals=np.concatenate([y[k,0]for k in keys])
  # independent design-matrix OLS
  x=np.column_stack([np.repeat(np.eye(len(keys)),[sum(k)for k in keys],axis=0),zz])
  assert abs(np.linalg.lstsq(x,vals,rcond=None)[0][-1]-scores[0,24])<1e-7
for r0 in read('tests.csv'):
 assert float(r0['ntrain'])>=6 and float(r0['ntest'])>=6
 assert abs(float(r0['false'])-float(r0['false_boot']))<.04
assert not any('url'in r0 for x in ['prior','may','april','maui']for r0 in json.load(open(x+'.json')))
print('Passed source identities, dual astrometry counts, injection scaling, Kepler coverage, physical occultation tests')
assert len(read('blocks16.csv'))==72 and len(read('splits16.csv'))==36
assert max(float(q['nearest_min'])for q in read('reconcile.csv'))<.13
assert all(float(q['max_allowed_scale'])<.43 for q in read('ceiling.csv')if float(q['permitted_background_rise'])==0)
assert all(int(q['shifts_allowing_unit'])==69 for q in read('ceiling.csv')if float(q['permitted_background_rise'])>=.007)
assert all(int(q['available'])==48684 for q in read('dipnoise.csv')if q['data']=='pdc'and q['group']=='all')
