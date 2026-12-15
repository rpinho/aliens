"""Recover the original per-scan spectra from the compact sibling release."""
from pathlib import Path
import json,numpy as np,sys,tempfile,subprocess,hashlib
base=Path(sys.argv[1] if len(sys.argv)>1 else '../mlc8')
with tempfile.TemporaryDirectory() as d:
 hs=json.loads((base/'headers.json').read_bytes())
 y=np.load(base/'window.npz',allow_pickle=False)['y']
 assert y.shape==(18,16,16384) and len(hs)==18
 for i,(h,z) in enumerate(zip(hs,y)):
  k=str(72331+2*i)
  assert h['id']==int(k) and h['sha']==hashlib.sha256(z.tobytes()).hexdigest()
  (Path(d)/(k+'.json')).write_text(json.dumps(h))
  np.save(Path(d)/(k+'.npy'),z)
 got=subprocess.check_output(['sh','verify.sh',d])
 assert got==Path('RESULTS.txt').read_bytes()
 print('18 scans, forecast counts matched')
