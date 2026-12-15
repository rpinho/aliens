import sys
import collections,hashlib
from fetch import *
def check():
 manifest=list(csv.DictReader(open('central_manifest.csv')))
 m=sorted((float(r['a']),float(r['b']),int(r['n']))for r in manifest)
 assert all(a[1]==b[0]for a,b in zip(m,m[1:]))
 p=list(csv.DictReader(open('central.csv')))
 iq=collections.Counter([tuple(list(r.values())[1:]) for r in p])
 print('unique/excess',len(iq),len(p)-len(iq))
 total=0
 assert len(iq)==len(p)==sum(n for _,_,n in m)==331
 assert (m[0][0],m[-1][1])==(2458727.5,2458733.5)
 if len(sys.argv)<2:return
 for f in sorted(Path(sys.argv[1]).glob('245*.html')):
  a,b=map(float,f.stem.split('_'))
  if a<m[0][0] or b>m[-1][1]:continue
  text=f.read_text()
  n=re.search('id="row-count">Found ([0-9,]+) record',text)
  if not n:assert 'No Observations Found'in text
  k=int(n[1].replace(',',''))if n else 0
  q=[v for v in m if v[0]>=a and v[1]<=b]
  assert len(q)
  z=sum(v[2]for v in q)
  assert z==k,(a,b,z,k)
  total+=1
 assert total>=len(m)
 print('regions',total,len(m),m[0][0],m[-1][1])
if __name__=='__main__':check()
