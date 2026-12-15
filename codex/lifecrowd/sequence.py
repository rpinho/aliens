from discover import *
from collections import defaultdict
from astropy.time import Time
def plan():
 data=sum([json.load(open(root/'src'/p)) for p in ['dates.json','historical.json']],[])
 rows=defaultdict(list)
 for r in sorted(data,key=lambda r:r['DATE_OBS']):
  if r['INSTRUME']not in ('kb55','kb81')or r['FILTER']not in ('gp','rp'):continue
  d=r['DATE_OBS'][:10];t=Time(r['DATE_OBS'].rstrip('Z'),scale='utc').jd+float(r['EXPTIME'])/172800
  if abs(t-2458730.164)<.61 and d!='2019-09-03':continue
  rows[(d,r['INSTRUME'])].append((t,r))
 res=[]
 for (d,c),obs in rows.items():
  win=[]
  for t,r in obs:
   if not win or t-win[-1][-1][0]>20/1440:win.append([])
   win[-1].append((t,r))
  def valid(w):
   b=[[t for t,r in w if r['FILTER']==f] for f in ('gp','rp')]
   return min(map(len,b))>=3 and abs(np.mean(b[0])-np.mean(b[1]))<20/1440
  win=[w for w in win if valid(w)]
  cand=[]
  for j,x in enumerate(win):
   for y in win[j+1:]:
    gap=24*(np.mean([t for t,r in y])-np.mean([t for t,r in x]))
    if 1.5<=gap<=4.5:cand.append((abs(gap-2.92),gap,x,y))
  if not cand:continue
  _,gap,a,b=min(cand,key=lambda z:z[0])
  print(d,c,round(gap,3),len(a),len(b))
  for visit,s in enumerate((a,b)):
   for time,r in s:res.append(dict(id=r['id'],camera=c,band=r['FILTER'],date=d,visit=visit,time=time))
 return res
if __name__=='__main__':Path('sequence.json').write_text(json.dumps(plan(),indent=1))
