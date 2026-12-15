from pathlib import Path
import json,numpy as np
raw=Path('../raw')
meta={p.stem:json.loads(p.read_text()) for p in sorted(raw.glob('*.json')) if p.stem.isdigit()}
Path('headers.json').write_text(json.dumps(meta,indent=2))
np.savez_compressed('spectra.npz',**{k:np.load(raw/(k+'.npy')) for k in meta})
