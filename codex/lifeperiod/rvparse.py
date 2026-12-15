from common import *
import hashlib,re
f=Path('../../lifenext/paper.txt')
assert hashlib.sha256(f.with_suffix('.pdf').read_bytes()).hexdigest()=='bc4a0e637a54a5a1b96905a17dacfb196e17131b843b80f28f79eb9134b7e10f'
text=f.read_text().split('Table B1. Radial velocity observations.')[1].split('Downloaded from')[0]
rows=[]
for line in text.splitlines():
 if re.match(r'^\d+\.\d+ ',line):
  a,b,c=[float(x)for x in line.replace('−','-').split()]
  rows.append(dict(time=a,rv=b,sigma=c))
assert len(rows)==43
write('B1.csv',rows)
