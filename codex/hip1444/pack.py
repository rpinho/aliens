import json,numpy as np
from pathlib import Path
a=[Path('../cache')/str(i)for i in range(71121,71137,3)]
d=[json.loads(p.with_suffix('.json').read_text())for p in a]
Path('headers.json').write_text(json.dumps(d,indent=1))
y=np.stack([np.load(p.with_suffix('.npy'))for p in a])
np.savez_compressed('window.npz',y=y)
