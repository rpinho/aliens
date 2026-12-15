from pathlib import Path
import json,hashlib
ids={r['id']:r for r in json.loads(Path('times.json').read_text())['data']}
n=b=0
for h in json.loads(Path('headers.json').read_text()):
 base=ids[h['id']]['url'].split('/')[-1]
 for pos,length,digest in h['reads']:
  p=Path('../cache')/(base+f'.{pos}.{length}')
  assert p.stat().st_size==length and hashlib.sha256(p.read_bytes()).hexdigest()==digest
  n+=1;b+=length
print('digest checks',n,b)
