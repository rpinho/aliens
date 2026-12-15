from census import *
def collect(x,y):
 d,more=get(x,y)
 if more:
  assert y-x>.004
  return collect(x,(x+y)/2)+collect((x+y)/2,y)
 f=Path('../'+str(x)+'_'+str(y)+'.html')
 if not d:assert 'KIC 8462852' in f.read_text()and 'No Observations Found' in f.read_text()
 assert all(x-.0001<=float(r[3])<=y+.0001 for r in d)
 entries.append((x,y,len(d),hashlib.sha256(f.read_bytes()).hexdigest()))
 return d
data=[];entries=[]
for a,b in [(2458729.5,2458731.5),(2458727.5,2458729.5),(2458731.5,2458733.5)]:
 data+=collect(a,b)
 with open('central.csv','w') as f:csv.writer(f,lineterminator='\n').writerows([['r','name','observer','jd','date','mag','err','band','type']]+sorted(data,key=lambda a:a[3]))
 with open('central_manifest.csv','w')as f:csv.writer(f,lineterminator='\n').writerows([['a','b','n','sha256']]+entries)
