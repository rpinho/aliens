from fetch import *
from fitlib import read
from collections import Counter
files={hashlib.sha256(f.read_bytes()).hexdigest():f for p in ['..','../../lifeoct'] for f in Path(p).glob('*.html')}
for m,raw in [('m-1','c-1'),('m1','c1'),('source23','base23'),('archive','photo'),('sha-1','check-1'),('sha1','check1')]:
 rows=[]
 for d in read(m+'.csv'):
  f=files[d['sha256']];a=parse(f)
  assert len(a)==int(d.get('n',d.get('rows'))) and int(d.get('partial','0'))==0
  if not a:assert 'No Observations Found'in f.read_text()
  rows+=a
 assert Counter(tuple(r[1:])for r in rows)==Counter(tuple(r.values())[1:]for r in read(raw+'.csv'))
 print(m,len(rows))
for r in read('dates.csv'):
 f=files[r['sha256']];a=parse(f);assert len(a)==int(r['n'])
 if not a:assert 'No Observations Found'in f.read_text()
 assert sorted([tuple(j[1:])for j in a])==sorted(tuple(d.values())[1:]for d in read('photo.csv')if r['a']<=d['date'][:10]<r['b'])
 print(r['a'],len(a))
