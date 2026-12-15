from pathlib import Path
import numpy as np,json,hashlib,sys
src=Path(sys.argv[1]if len(sys.argv)>1 else '../greenbank')
arc=json.loads(Path('archive.json').read_text())
p=Path('../cache')
dd=[np.load(p/f'{i}.npz')for i in range(6)]
x=np.stack([q['data']for q in dd])
reads=[json.loads(str(q['reads']))for q in dd]
for a,j in zip(arc,reads):
 for pos,n,h in j:
  f=p/(a['url'].split('/')[-1]+f'.{pos}.{n}')
  assert f.stat().st_size==n and hashlib.sha256(f.read_bytes()).hexdigest()==h
np.savez_compressed('all.npz',data=x)
Path('reads.json').write_text(json.dumps(reads,indent=1)+'\n')
initial=np.load(src/'powers.npz')['power'][:6]
assert np.array_equal(initial,x[:,::3])
Path('first.sha').write_text(hashlib.sha256(initial.tobytes()).hexdigest()+'\n')
print('All prior rows replicated',x.shape,sum(j[1] for i in reads for j in i))
