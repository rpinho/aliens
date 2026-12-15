from pathlib import Path
import json,hashlib,sys,numpy as np
cache=Path(sys.argv[1]);catalog={x['id']:x for x in json.loads(Path('catalog.json').read_text())['data']}
a=[];raw=[]
for i in list(range(70363,70379,3))+list(range(70399,70415,3)):
 m=json.loads((cache/f'{i}.json').read_text());y=np.load(cache/f'{i}.npy')
 assert m['id']==i and len(m['reads'])==35 and hashlib.sha256(y.tobytes()).hexdigest()==m['sha']
 for p,n,dig in m['reads']:
  b=(cache/(catalog[i]['url'].split('/')[-1]+f'.{p}.{n}')).read_bytes()
  assert len(b)==n and hashlib.sha256(b).hexdigest()==dig
 a.append(m);raw.append(y)
print('bytes',sum(n for m in a for _,n,_ in m['reads']))
Path('headers.json').write_text(json.dumps(a,indent=1))
np.savez_compressed('window.npz',y=np.stack(raw))
