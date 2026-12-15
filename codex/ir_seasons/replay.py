import numpy as np, season, shared, csv, runpy
assert not season.controls()[2]
assert shared.controls()[2]
runpy.run_path('shared.py',run_name='__main__')
a=shared.read('object')
early=[r for r in a if float(r['mjd'])<61000]
assert shared.estimate(early) is None
for m in [season,shared]:
 x=m.estimate(a)
 for b in [4,5,6]:
  z=[dict(r,epsf=float(r['epsf'])*2,aperture=float(r['aperture'])*2) if float(r['mjd'])>=61200 and int(r['detector'])==b else r for r in a]
  expected=np.ones((2,1))
  if b==4:expected/=2
  else:expected[b-5]*=2
  np.testing.assert_allclose(m.estimate(z)/x,expected+np.zeros_like(x))
assert all(float(r['change'])<1.10 for r in shared.read('results') if r['band']=='5')
