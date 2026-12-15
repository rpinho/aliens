from pathlib import Path
import numpy as np,json,hashlib,sys
p=Path(sys.argv[1])
ids=list(range(72331,72342,2))
rows=[json.loads((p/f'{i}.json').read_text())for i in ids]
data=np.stack([np.load(p/f'{i}.npy',allow_pickle=False)for i in ids])
assert all(hashlib.sha256(a.tobytes()).hexdigest()==r['sha']for a,r in zip(data,rows))
np.savez_compressed('early.npz',y=data)
Path('headers.json').write_text(json.dumps(rows,indent=1))
