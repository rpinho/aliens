from get import *
from fitlib import *
p=next(r for r in read('opportunities.csv')if r['label']=='G03')
P=float(p['P']);dp=(float(p['hi'])-float(p['lo']))/2
dates={-1:['2016-08-09','2016-08-11'],1:['2022-09-26','2022-09-28'],2:['2025-10-19','2025-10-21']}
def cycle(n):
 t=T+n*P;dt=.4375+.004+abs(n)*dp
 l=Time(dates[n][0],scale='utc').jd;r=l+2
 a=query(float(l),float(r));save('cycle'+str(n),a)
 query(*dates[n])
 who=set()
 for x,z in zip(a,bjd([float(k[3])for k in a])if a else []):
  if abs(z-t)<=dt:who.add(x[2])
 print(n,'ROWS',len(a),'WHO',who,flush=True)
 return sorted(who)
def main():
 who={}
 for n in dates:
  who[n]=cycle(n)
  (folder/'queries.json').write_text(json.dumps(log,indent=1))
 (folder/'selected.json').write_text(json.dumps(who,indent=1))
if __name__=='__main__':main()
