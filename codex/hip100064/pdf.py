import numpy as np,hashlib,pymupdf
from pathlib import Path
pdf=Path('../../painter99572/paper.pdf')
assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='cec567e79b6c107a05295628fed7b1f8a77e91c607855142984049c4af85a54e'
d=pymupdf.open(pdf)
assert 'HIP100064\nDrift Rate: 0.051 Hz/s -- MJD: 57529.33332' in d[11].get_text()
data=[]
for j in range(792,798):
 pix=pymupdf.Pixmap(d,j);assert (pix.width,pix.height,pix.n)==(698,129,3)
 q=np.frombuffer(pix.samples,dtype=np.uint8).reshape(129,698,3)
 data.append(q[np.floor((np.arange(16)+.5)*129/16).astype(int)].sum(-1,dtype=np.int16))
np.savez_compressed('panels.npz',samples=np.array(data))
import re
txt=d[11].get_text()
panels=re.findall(r'([^\n]+)\nDrift Rate: ([-.\d]+) Hz/s -- MJD: ([.\d]+).*?from ([.\d]+) Mhz',txt,re.S)
labels={a:b for a,_,_,b in panels}
assert len(labels)==6 and labels['HIP100064']=='1412.48539' and labels['HIP54677']=='1412.48393'
assert 'of these stars occur at exactly 1412.48393 MHz.' in d[10].get_text()
