from visits import *
from astropy.time import TimeDelta
def conditions():
 rows=[]
 for n,(lab,a,b)in enumerate(primary()):
  q=intervals(physical,24+2*.004*24)
  hard=[(max(l,a),min(r,b))for l,r in q if l<b and r>a]
  if hard:assert len(hard)==1
  p=(a+b)/2
  nearest=[]
  for order in (-3,-2,1):
   z=t[physical]-order*p
   j=np.argmin(abs(z))
   nearest.append(abs(z[j])-width[physical][j]/2)
  rows.append(dict(label=lab,lo=a,hi=b,P=p,earliest=iso(T0+2*a),latest=iso(T0+2*b),contacts_begin=iso(T0+2*a-.4415),contacts_end=iso(T0+2*b+.4415),robust_24h_lo=hard[0][0]if hard else None,robust_24h_hi=hard[0][1]if hard else None,nearest_hours=24*min(nearest),min3=nearest[0],min2=nearest[1],plus1=nearest[2]))
 write('opportunities.csv',rows)
def visit():
 groups=json.load(open('archive.json'))
 rows={r['id']:r for z in groups for r in z.get('rows',[])}
 print('queries',len(groups),'failed',sum('error'in g for g in groups),'frames',len(rows))
 frames=list(rows.values());utc0=Time([r['DATE_OBS'].removesuffix('Z')for r in frames],scale='utc',location=origin)
 start=(utc0.tdb+utc0.light_travel_time(src)).jd;end=start+np.array([r['EXPTIME']for r in frames])/86400
 summary=[];spans=[]
 for name,l,r in primary():
  parts=[]
  for n in (-2,-1,1,2):
   x,y=sorted([T0+l*n,T0+r*n])
   if x>Time('2026-12-11').jd or y<Time('2014-01-01').jd:continue
   ok=(start<y+.4375)&(end>x-.4375)
   if len(frames):
    lo,hi=np.sort(np.array([(start[ok]-.4375-T0)/n,(end[ok]+.4375-T0)/n]),axis=0)
    for a,b in zip(lo,hi):parts.append((max(a,l),min(b,r)))
   summary.append(dict(name=name,order=n,beg=iso(x-.4375),finish=iso(y+.4375),frames=sum(ok),sites='/'.join(sorted(set(frames[i]['SITEID']for i in np.flatnonzero(ok)))),dates='/'.join(sorted(set(frames[i]['DATE_OBS'][:10]for i in np.flatnonzero(ok))))))
  edge=l;gaps=[]
  for x,y in sorted(parts):
   if x>edge:gaps.append((edge,x))
   edge=max(edge,y)
  if edge<r:gaps.append((edge,r))
  for x,y in gaps:spans.append(dict(name=name,l=x,r=y,portion=(y-x)/(r-l),nextstart=iso(T0+2*x),nextend=iso(T0+2*y)))
  print(name,'exposures',len(parts),'remaining',round(sum(y-x for x,y in gaps)/(r-l),5))
 write('ground.csv',summary);write('uncovered.csv',spans)
if __name__=='__main__':conditions();visit()
