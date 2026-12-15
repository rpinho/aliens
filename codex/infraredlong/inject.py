"""Measure changes to real images after shifting part of a fitted Gaussian."""
from replay import *
import json
base=json.load(open("prior.json"))["B0"]
results=[]
for b,anchor in [(3,'ga'),(4,'w1')]:
 s=next(r for r in stats if (r['band'],r['free'],r['anchor'],r['matched'])==(b,0,anchor,1))
 ctrl=[r for r in residuals if (r['band'],r['free'],r['anchor'],r['matched'])==(b,0,anchor,1) and r['name']!=target]
 idx=[next(i for i,u in enumerate(wise) if u['designation']==r['name']) for r in ctrl]
 model=[fit(i,b,True,components=True) for i in idx]
 d0=[fit(i,b,False)[0] for i in idx]
 for fraction in [1-1/base['ratio_w'+str(b)],.5]:
  for dist in [0,.25,.5,1.,1.75,2.5]:
   radii=[];edges=0
   for j,i in enumerate(idx):
    pos=np.array([ctrl[j]['east'],ctrl[j]['north']])
    for angle in np.arange(8)*np.pi/4:
     change=fraction*(model[j](dist*np.cos(angle),dist*np.sin(angle))-model[j](0,0))
     displaced,_,edge=fit(i,b,False,change=change)
     radii.append(norm(pos+displaced-d0[j])); edges+=edge
   r=np.array(radii)
   if dist==0:
    assert np.allclose(r[::8],[z['radial'] for z in ctrl])
   results.append(dict(band=b,fraction=fraction,offset=dist,n_controls=len(idx),n_cases=len(r),p95=s['p95'],within95=sum(r<=s['p95']+1e-7),target=s['distance'],within_target=sum(r<=s['distance']),minimum=min(r),median=np.median(r),edge=edges))
save("injections",results)
