from get import *
from collections import defaultdict
from astropy.time import Time
def times(r):return Time(r['DATE_OBS'].rstrip('Z'),scale='utc').jd
def choose(rows):
 groups=defaultdict(list)
 for r in sorted(rows,key=lambda z:z['DATE_OBS']):
  groups[r['INSTRUME'],r['DATE_OBS'][:10],r['FILTER']].append(r)
 center=2458730.164+1367.8
 selected=[];table=[]
 for c in ['sq39','kb24']:
  choices=[]
  for day in sorted({d for camera,d,b in groups if camera==c}):
   seq=[groups[c,day,b]for b in ('B','ip')]
   dist=np.array([times(r)-center for r in sum(seq,[])])
   event=day in ['2023-06-01','2023-06-02']
   control=(min(abs(dist))>1.12 and min(map(len,seq))>=4)
   print(c,day,[len(a)for a in seq],dist.mean().round(2),event,control)
   if control:choices.append((abs(dist.mean()),day))
   table.append([c,day,*map(len,seq),dist.mean(),int(event),int(control)])
   if event:selected+=sum(seq,[])
  eligible=sorted(choices)[:16]
  print('TOTAL',c,len(eligible))
  for x,day in eligible:
   for b in ('B','ip'):
    r=groups[c,day,b]
    selected+=[r[i]for i in np.rint(np.linspace(0,len(r)-1,min(len(r),6))).astype(int)]
 with open('inventory.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(['camera','day','B','ip','delta','event','eligible']);w.writerows(table)
 return sorted(selected,key=lambda x:(x['DATE_OBS'][:10]not in ['2023-06-01','2023-06-02'],x['DATE_OBS']))
if __name__=='__main__':
 allrows=json.load(open('../all.json'))
 selected=choose(allrows)
 Path('selected.json').write_text(json.dumps(strip(selected),indent=1))
 print(len(selected),flush=True)
 with concurrent.futures.ThreadPoolExecutor(4)as pool:out=list(pool.map(pull,selected))
 Path('files.json').write_text(json.dumps(out,indent=1))
