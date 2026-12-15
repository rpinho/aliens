"""Compare Gregorian UTC, MJD, and GUPPI name clocks, with no target-name filter."""
import json,csv,calendar,random,datetime as dt,re,email.utils,urllib.parse
from pathlib import Path
from times import times,mjd
def near(r,t):return r['telescope']=='GBT' and abs((t-r['mjd'])*86400)<=300+1e-5
def epoch(t):
 if isinstance(t,float):return (t-40587)*86400
 return calendar.timegm(dt.datetime.fromisoformat(t).timetuple())
def alternate(r,t):
 return r['telescope']=='GBT' and abs(email.utils.parsedate_to_datetime(r['utc']).timestamp()-epoch(t))<=300+1e-5
def clock(r):
 m=re.search(r'guppi_(\d+)_(\d+)_',r['url'])
 return int(m[1])+int(m[2])/86400
def test():
 rng=random.Random(7816)
 count=[0]*4
 for i in range(4096):
  t=(rng.randrange(55000,65000)*86400+rng.randrange(86400))/86400
  tid=rng.choice(['alias','wrong-name',''])
  def make(x,tel='GBT'):
   return {'mjd':x,'target':tid,'telescope':tel,'utc':email.utils.formatdate(round(epoch(x)),usegmt=True)}
  pos=make(t+rng.randint(-300,300)/86400)
  for j,r in enumerate([pos,make(t+rng.choice([-1,1])*rng.randint(301,1200)/86400),make(t+rng.randint(1,99)),dict(pos,telescope='Parkes')]):
   assert near(r,t)==alternate(r,t)
   count[j]+=near(r,t)
 print('metadata gates',count);assert count==[4096,0,0,0]
test()
out=[]
for name,t in times.items():
 v=mjd(t); path=next(Path(name+suffix) for suffix in ['.full','.json','.retry'] if Path(name+suffix).is_file())
 d=json.loads(path.read_text());limit=2000
 if 'url'in d:
  query=urllib.parse.parse_qs(urllib.parse.urlparse(d['url']).query)
  for k,bound in [('time-start',v-.1),('time-end',v+.1)]:assert abs(float(query[k][0])-bound)<.000005
  limit=int(query['limit'][0]);d=d['data']
 assert d['result']=='success' and len(d['data'])<limit
 a=d['data'];assert len(set(r['id']for r in a))==len(a)
 assert abs((v-40587)*86400-epoch(t))<.00001
 for r in a:
  assert r['telescope']=='GBT' and abs(r['mjd']-v)<.100005
  assert near(r,v)==alternate(r,t)
  assert abs((r['mjd']-clock(r))*86400)<1 and abs(email.utils.parsedate_to_datetime(r['utc']).timestamp()-epoch(r['mjd']))<1
 if path.suffix=='.full':
  b=json.loads(Path(name+'.retry').read_text())['data']['data']
  assert {r['id']for r in b}=={r['id']for r in a if abs(r['mjd']-v)<.07}
 close=[r for r in a if near(r,v)]
 hit=[r for r in close if r['target']==name]
 nearest=min(a,key=lambda r:abs(r['mjd']-v),default=None)
 out.append([name,t,len(a),len(set(r['mjd'] for r in a)),len(close),len(hit),nearest['target'] if nearest else '',round((nearest['mjd']-v)*86400) if nearest else ''])
print(out)
assert [r[2]for r in out]==[192,0,0,138,0,0]
assert [r[4]for r in out]==[0,0,0,6,0,0] and out[3][5:]==[3,'TIC459942762',18]
with open('summary.csv','w') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['target','UTC_or_MJD','n_files','n_distinct_starts','any_within_5min','target_within_5min','nearest_target','delta_s'])
 w.writerows(out)
