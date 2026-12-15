import numpy as np,hashlib,pymupdf
from pathlib import Path
pdf=Path('../../painter99572/paper.pdf')
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='cec567e79b6c107a05295628fed7b1f8a77e91c607855142984049c4af85a54e'
d=pymupdf.open(pdf)
assert 'HIP1444\nDrift Rate: -0.071 Hz/s -- MJD: 57522.55365' in d[25].get_text()
data=[]
for j in range(1006,1012):
 pix=pymupdf.Pixmap(d,j);assert (pix.width,pix.height,pix.n)==(465,103,3)
 q=np.frombuffer(pix.samples,dtype=np.uint8).reshape(103,465,3)
 data.append(q[np.floor((np.arange(16)+.5)*103/16).astype(int)].sum(-1,dtype=np.int16))
np.savez_compressed('panels.npz',samples=np.array(data))
