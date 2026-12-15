"""Small portable coadd arrays. Additional raw files only required for full regeneration."""
from pathlib import Path
import numpy as np,csv
D=np.load('../pack.npz')
keys={r['hp'] for r in csv.DictReader(open('targets.csv'))}
np.savez_compressed('coadds.npz',**{k:D[k] for k in D.files if any(k.startswith(h+b+'_') for h in keys for b in 'BRZ')})
