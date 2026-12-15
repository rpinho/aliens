from astrometry import *
import astrometry as a
from scipy.stats import norm
def single(i,e):
 selected=[j-1 for j,r in enumerate(z)if int(r['b'])==3 and int(r['epoch'])==e and int(r['valid'])>0 and valid_pair(im[j:j+1,i])]
 return np.array(sorted(selected,key=lambda j:z[j]['mjd']),int)
def run():
 out=[]
 for b in (0,1):
  for g in ('gaussian','empirical'):
   if g=='empirical':radial(3,0)
   a.frames=single
   for h in ['all','0','1']:out.append(fit(0,b,3,g,h))
   a.frames=frames
 write('w3only.csv',out)
 # Simple predicted locations and distance, diffuse contribution fraction sensitivity
 r=src[0]
 sky=np.array([15*(5+13/60+46.539/3600),-25-11/60-10.82/3600])
 s0=at([r],2010.16)[0]
 projected=np.array([np.cos(np.deg2rad(s0[1])),1])*3600
 records=[]
 for frac in [1.,.8,.6,.4]:
  obj=s0+(sky-s0)/frac
  for t in [2010.16,2010.68,2024.70,2027.,2030.]:
   center=at([r],t)[0]
   east,north=(obj-center)*projected
   d=np.hypot(east,north)
   records.append(dict(fraction=frac,t=t,star_ra=center[0],star_dec=center[1],fixed_ra=obj[0],fixed_dec=obj[1],east=east,north=north,separation=d,F1130widths=d/.390,projection_error_for_90pct_at_1pct=d/(norm.ppf(.99)+norm.ppf(.9))))
 assert abs(records[0]['separation']-.7)<.01
 # Alternative scenario: position fixed at the star's original position, not W3's centroid.
 write('future.csv',records)
 inj=list(csv.DictReader(open('injections.csv')))
 for r in inj:
  if r['background']=='normal'and r['kind']==r['inject']:
   gap=float(r['sep'])*float(r['snr'])
   assert abs(norm.cdf(gap/2)-float(r['midpoint_on']))<.03
   assert abs(norm.cdf(gap/2)-float(r['midpoint_off']))<.03
 # Verify previous failed frame-selection rule, preserving original invalid data.
 assert max(sum(np.isfinite(im[j:j+2,i]).all()for j in range(0,40,2))for i in range(len(src)))==1
 assert len(frames(0,0))==13 and len(frames(0,1))==5
for name in ('relative','loose_relative'):
 rows=list(csv.DictReader(open(name+'.csv')))
 for epoch in ('0','1'):
  for profile in ('gaussian','empirical'):
   rr=[r for r in rows if r['epoch']==epoch and r['half']=='all'and r['profile']==profile]
   mask=np.array([5<=float(src[int(r['i'])]['snr'])<=10 for r in rr[1:]])
   p=np.array([float(r['projection'])for r in rr])
   print(name,epoch,profile,'target',round(p[0],3),'controls',len(mask),'abs >= target',sum(abs(p[1:])>=abs(p[0])),'similar',sum(mask),sum(abs(p[1:][mask])>=abs(p[0])))
if __name__=='__main__':run()
