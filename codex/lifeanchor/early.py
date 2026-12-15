from source import *
from collections import defaultdict
from astropy.time import Time
def read():
 a=dt.datetime(2016,10,8);b=dt.datetime(2016,11,28)
 dates=[a+dt.timedelta(days=i)for i in range(0,(b-a).days,3)]+[b]
 with concurrent.futures.ThreadPoolExecutor(3)as pool:res=list(pool.map(query,zip(dates,dates[1:])))
 rows=list({r['id']:r for r in sum(res,[])if r['INSTRUME']=='kb27'and r['PROPID']=='HAW2016A-002'and r['FILTER']in ['gp','rp','ip']}.values())
 return sorted(rows,key=lambda r:r['DATE_OBS'])
def select(rows):
 a=defaultdict(list)
 for r in rows:
  t=dt.datetime.fromisoformat(r['DATE_OBS'])
  a[str(t.date())].append(r)
 dates=[];best=[];other=[];out=[]
 for day,v in sorted(a.items()):
  g=[]
  for r in v:
   if not g or (dt.datetime.fromisoformat(r['DATE_OBS'])-dt.datetime.fromisoformat(g[-1][0]['DATE_OBS'])).total_seconds()>600:g.append([])
   g[-1].append(r)
  full=[q for q in g if min(sum(r['FILTER']==b for r in q)for b in ['gp','rp','ip'])>=3]
  span=(dt.datetime.fromisoformat(full[-1][0]['DATE_OBS'])-dt.datetime.fromisoformat(full[0][0]['DATE_OBS'])).total_seconds()if full else 0
  e=abs((dt.datetime.fromisoformat(day)-dt.datetime(2016,11,2)).days)
  print(day,len(v),len(g),len(full),span,flush=True)
  if not e:out.extend(v)
  elif span>=2700:best.append((e,day,full[0]+full[-1]))
  elif full:other.append((e,day,full[0]))
 for e,d,items in (sorted(best)+sorted(other)if len(best)<5 else sorted(best))[:12]:out.extend(items)
 return out
if __name__=='__main__':
 rows=read();Path('../prior.json').write_text(json.dumps(rows))
 Path('prior.json').write_text(json.dumps(strip(rows),indent=1))
 chosen=select(rows)
 Path('maui.json').write_text(json.dumps(strip(chosen),indent=1))
 print(len(chosen),flush=True)
