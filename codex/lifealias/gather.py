from census import *
from fitlib import T
import math
def collect(x,y):
 d,more=get(x,y)
 f=Path('../'+str(x)+'_'+str(y)+'.html')
 s=f.read_text();n=re.search('id="row-count">Found ([0-9,]+) record',s)
 if not n:assert 'No Observations Found'in s
 k=int(n[1].replace(',','')) if n else 0
 if more or k>25:
  assert y-x>.002
  z=collect(x,(x+y)/2)+collect((x+y)/2,y)
  assert len(z)==k
  return z
 assert len(d)==k and all(x-.0001<=float(r[3])<=y+.0001 for r in d)
 entries.append((x,y,len(d),hashlib.sha256(f.read_bytes()).hexdigest()))
 return d
if __name__=='__main__':
 for cycle in [1,-1]:
  t=math.floor(T+cycle*1295.7933)
  entries=[]
  data=collect(t-1.5,t+1.5)
  print('central',cycle,len(data),flush=True)
  with open(f'c{cycle}.csv','w') as f:csv.writer(f,lineterminator='\n').writerows([['r','name','observer','jd','date','mag','err','band','type']]+sorted(data,key=lambda a:a[3]))
  with open(f'm{cycle}.csv','w') as f:csv.writer(f,lineterminator='\n').writerows([['a','b','n','sha256']]+entries)
