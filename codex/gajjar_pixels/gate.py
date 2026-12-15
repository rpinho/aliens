import numpy as np,csv
from pathlib import Path
rows=list(csv.DictReader(open('matches.csv')))
assert len(rows)==7
for r in rows:
 c=np.loadtxt(r['case']+'.csv',delimiter=',');assert c.shape==(12,6)
 for m in (c[:6],c[6:]):
  assert all(m.argmax(1)==np.arange(6))
  assert m[~np.eye(6,dtype=bool)].max()<.1
  assert (np.diag(m)[1:].min()>.5)==(r['case']!='G21-06')
 assert int(r['sign'])==1
z=list(csv.DictReader(open('residual.csv')))
assert len(z)==42 and [(r['case'],r['block'],r['delta'])for r in z if r['delta']!='0']==[('G21-06','6','1')]
assert float(z[35]['held'])<.5
m=list(csv.DictReader(open('width.csv')))
assert [r['width']for r in m]==['1030']*5+['1032']
assert min(float(r['last8'])for r in m)>.60
print('6 of 7 pass fixed comparison. The wide panel fails. Exploratory changes retained.')
