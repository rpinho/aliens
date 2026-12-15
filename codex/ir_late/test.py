from measure import *
from gates import images,SPAN,EARLY,LATE,endpoint
import numpy as np
assert G[ID]['source_id']==ID and len(G)==131
assert 1459<SPAN<1462
assert abs(AX@CROSS)<1e-12
assert abs(np.linalg.norm(CROSS)-1)<1e-12
# Test both centroids at edge pixel phases, and a flat or invalid postage stamp.
grid=np.array([(x,y) for x in np.linspace(-.8,.8,17) for y in np.linspace(-.8,.8,17)])
stamps=150*np.exp(-((X-grid[:,0,None,None])**2+(Y-grid[:,1,None,None])**2)/2)+40
for a in measurements(stamps)[:2]:
    assert np.max(np.linalg.norm(a-grid,axis=1))<.004
junk=stamps[:2].copy();junk[0]=0;junk[1,5,4]=np.nan
assert all(np.isnan(a).all() for a in measurements(junk)[:2])
wing=stamps[:5].copy();wing[:,5,8]=np.nan
assert np.isfinite(measurements(wing)[0]).all()
assert np.max(abs(measurements(wing)[0]-grid[:5]))<.001
wing[:,4,4]=np.nan
assert not np.isfinite(measurements(wing)[0]).any()
try:endpoint({EARLY:np.array([0,0,0,0,0,1]),LATE:np.array([14,0,0,0,0,-1])})
except AssertionError:pass
else:raise RuntimeError('opposed scans should fail')
for r in images():print(r)
