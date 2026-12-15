from fetch import *
from fitlib import *
from urllib.parse import urlencode
import math,json,sys
folder=Path('../private');folder.mkdir(exist_ok=True)
url0=base.split('&start_date')[0]
log=[]
def query(a,b,who=None):
 params=dict(start_date=a,end_date=b)
 if who:params['observer']=who
 url=url0+'&'+urlencode(params)
 path=folder/(hashlib.sha256(url.encode()).hexdigest()[:20]+'.html')
 if not path.exists():
  for attempt in range(3):
   try:
    time.sleep(1.3)
    r=requests.get(url,timeout=35);r.raise_for_status();path.write_bytes(r.content);break
   except requests.RequestException:
    if attempt==2:raise
 data=parse(path);s=path.read_text()
 n=re.search('id="row-count">Found ([0-9,]+) record',s)
 if not n:assert 'No Observations Found'in s
 k=int(n[1].replace(',','')) if n else 0
 print(a,b,who,k,flush=True)
 assert all(q[2]==who for q in data)if who else True
 log.append(dict(url=url,path=path.name,n=k,sha=hashlib.sha256(path.read_bytes()).hexdigest()))
 if k<=25:
  assert len(data)==k
  return data
 if not isinstance(a,float):return None
 mid=(a+b)/2
 assert b-a>.0001
 new=query(a,mid,who)+query(mid,b,who)
 if len(new)!=k:new=list({tuple(q[1:]):q for q in new}.values())
 assert len(new)==k
 return new
def save(name,rows):
 with (folder/(name+'.csv')).open('w')as f:csv.writer(f,lineterminator='\n').writerows([['r','name','observer','jd','date','mag','err','band','type']]+sorted(rows,key=lambda q:float(q[3])))
def main():
 right=2459767.5;left=right-4
 c=query(left,right);save('center',c)
 chk=query('2022-07-04','2022-07-06')
 if chk is not None:save('check',chk)
 if c:
  x=bjd([float(q[3])for q in c])-(T+1035.11)
  for q,z in zip(c,x):
   if abs(z)<.6:print(q[2],round(float(z),5),q[7],q[8],flush=True)
  who=sorted({q[2]for q,z in zip(c,x)if abs(z)<.6})
  out=[]
  for obs in who:
   out+=query(left-18,left,obs)+query(right,right+18,obs);save('baseline',out)
 (folder/'manifest.json').write_text(json.dumps(log,indent=1))
if __name__=='__main__':main()
