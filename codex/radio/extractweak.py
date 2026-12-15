"""Optional regeneration with NumPy and the prior referee's local weak.npy slice."""
from pathlib import Path
import numpy as np, hashlib,sys,csv,json
p=Path(sys.argv[1])
x=np.load(p,allow_pickle=False)
assert x.shape==(16,4001)
rows=np.column_stack([np.arange(16),x.argmax(axis=1)-2000,np.median(x,axis=1),np.max(x,axis=1)])
with open("weak-rows.csv","w",newline='') as out:
 w=csv.writer(out)
 w.writerow(['row','peak_index_relative_to_center','median_power','peak_power'])
 w.writerows((int(i),int(j),float(m),float(z)) for i,j,m,z in rows)
meta=dict(source='seti_radio_1213_referee/r2/_referee_audit/weak.npy',
 sha256=hashlib.sha256(p.read_bytes()).hexdigest(),shape=x.shape,reference_channel=171821987,
 fch1_hz=1926269531.25,foff_hz=-2.835503418452676,dt_seconds=17.986224128,
 scan='spliced_blc0001020304050607_guppi_57552_35550_HIP102362_0048.gpuspec.0000.h5')
Path('weak-meta.json').write_text(json.dumps(meta,indent=2)+'\n')
