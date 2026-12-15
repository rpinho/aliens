from census import *
from urllib.parse import urlencode
import collections
from functools import lru_cache
def collect(who,a,b):
 url=base.split('&start_date')[0]+'&'+urlencode(dict(start_date=a,end_date=b,observer=who))
 f=Path(f'../{who}_{a}_{b}.html')
 if not f.exists():
  time.sleep(1.5);r=requests.get(url,timeout=25);r.raise_for_status();f.write_bytes(r.content)
 d=parse(f);s=f.read_text()
 n=re.search('id="row-count">Found ([0-9,]+) record',s)
 if not n:assert 'No Observations Found' in s
 k=int(n[1].replace(',','')) if n else 0
 assert all(r[2]==who for r in d)
 print(who,a,b,k,flush=True)
 if k<=25:
  assert len(d)==k
  log.append((url,hashlib.sha256(f.read_bytes()).hexdigest(),k))
  return d
 m=(a+b)/2
 assert b-a>1/2048
 new=collect(who,a,m)+collect(who,m,b)
 if len(new)!=k:
  tmp={tuple(r[1:]):r for r in new};assert len(tmp)==k
  return list(tmp.values())
 return new
if __name__=='__main__':
 log=[];out=[]
 for who in ['TRE','UJHA','GJP','EEY','CIVA']:
  for a,b in [(2458715.5,2458727.5),(2458733.5,2458745.5)]:
   out+=collect(who,a,b)
   with open('targeted.csv','w')as f:csv.writer(f,lineterminator='\n').writerows([['r','name','observer','jd','date','mag','err','band','type']]+out)
   with open('targeted_sources.csv','w')as f:csv.writer(f,lineterminator='\n').writerows([['url','sha256','rows']]+log)
