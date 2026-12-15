from common import *
import re
f=Path('../../lifenext/paper.txt')
assert hashlib.sha256(f.with_suffix('.pdf').read_bytes()).hexdigest()=='bc4a0e637a54a5a1b96905a17dacfb196e17131b843b80f28f79eb9134b7e10f'
text=f.read_text().split('Table B2. LCO photometry observations.')[1].split('APPENDIX C:')[0]
rows=[]
for line in text.splitlines():
 if re.match(r'^\d+\.\d+ ',line):
  t,f,s=[float(x)for x in line.split()]
  rows.append(dict(mid=t+2457000,flux=f,error=s))
print(len(rows));write('b2.csv',rows)
