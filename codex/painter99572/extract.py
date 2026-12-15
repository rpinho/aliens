import numpy as np,hashlib,pymupdf,json
from pathlib import Path
pdf=Path('../paper.pdf');d=pymupdf.open(pdf);p=d[11]
txt=p.get_text()
assert 'HIP99572\nDrift Rate: -0.071 Hz/s -- MJD: 57514.40640' in txt
data=[]
for j in range(822,828):
 pix=pymupdf.Pixmap(d,j);assert (pix.width,pix.height,pix.n)==(698,129,3)
 q=np.frombuffer(pix.samples,dtype=np.uint8).reshape(129,698,3)
 # Sample the center of each 16-row integration. Sum RGB for monotone heat map.
 data.append(q[np.floor((np.arange(16)+.5)*129/16).astype(int)].sum(-1,dtype=np.int16))
np.savez_compressed('panels.npz',samples=np.array(data))
Path('figure.json').write_text(json.dumps(dict(pdf_sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(),page=12,image_xrefs=list(range(822,828)),drift=-.071,printed_mjd='57514.40640',reference_mhz=1498.44515),indent=1)+'\n')
import re
labels=re.findall(r'([^\n]+)\nDrift Rate: ([-.\d]+) Hz/s -- MJD: ([.\d]+)',txt)
assert sorted((a.upper(),float(b),c)for a,b,c in labels)==sorted((r['target'],r['drift'],r['stamp'])for r in json.loads(Path('clocks.json').read_text()))
