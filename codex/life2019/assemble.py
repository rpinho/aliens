from fitlib import *
from urllib.parse import urlparse,parse_qs
from pathlib import Path
import sys,hashlib,re
def run():
 q=read('central.csv');r=read('targeted.csv')
 assert len(q)==331
 allrows=q+r
 assert len({tuple(list(t.values())[1:])for t in allrows})==len(allrows)
 groups=set(t['observer']for t in q if abs(float(t['jd'])-T)<.49)
 assert groups=={'CIVA','TRE','GJP','EEY','UJHA'}
 idx=read('targeted_sources.csv')
 for g in sorted(groups):
  a=[]
  for f in idx:
   k=parse_qs(urlparse(f['url']).query)
   if k['observer']==[g]:a.append([float(k['start_date'][0]),float(k['end_date'][0]),int(f['rows'])])
  a.sort();assert a[0][0]==2458715.5 and a[-1][1]==2458745.5
  assert [(l[1],m[0])for l,m in zip(a,a[1:]) if l[1]!=m[0]]==[(2458727.5,2458733.5)]
  assert sum(m for x,y,m in a)==sum(z['observer']==g for z in r)
  print(g,len(a),sum(x[2]for x in a))
 with open('merged.csv','w')as f:
  w=csv.DictWriter(f,list(q[0]),lineterminator='\n');w.writeheader();w.writerows(sorted(allrows,key=lambda r:r['jd']))
 if len(sys.argv)>1:
  from fetch import parse
  orig={hashlib.sha256(f.read_bytes()).hexdigest():f for f in Path(sys.argv[1]).glob('*.html')}
  for s,rows in [(idx,r),(read('central_manifest.csv'),q)]:
   out=[]
   for f in s:
    h=orig[f['sha256']];d=parse(h)
    if not d:assert 'No Observations Found' in h.read_text()
    assert len(d)==int(f.get('rows',f.get('n')))
    out+=d
   assert sorted(out)==sorted(list(t.values())for t in rows)
  print('All raw measurements match')
if __name__=='__main__':run()
