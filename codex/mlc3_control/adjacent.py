"""Make temporary, local late inputs from the companion MLc8 windows."""
import tempfile,sys,hashlib,json,subprocess
import numpy as np
from pathlib import Path
directory=Path(sys.argv[1])
h=json.loads((directory/'headers.json').read_text())
name='late.npz' if len(h)==6 else 'window.npz'
y=np.load(directory/name,allow_pickle=False)['y']
assert len(h)==len(y) and len(h) in (6,18)
with tempfile.TemporaryDirectory()as temp:
 for a,b in zip(h[-6:],y[-6:]):
  assert hashlib.sha256(b.tobytes()).hexdigest()==a['sha']
  p=Path(temp)/str(a['id'])
  p.with_suffix('.json').write_text(json.dumps(a))
  np.save(p,b)
 subprocess.run(['sh','late.sh',temp],check=True)
