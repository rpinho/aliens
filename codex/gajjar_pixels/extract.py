import sys,pymupdf as p,numpy as np
from pathlib import Path
from scipy.spatial import cKDTree
import matplotlib as m,hashlib
assert hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest()=='a3c07254a9a0a70767ba426e8974bae755c99d98b19c34806f22ec308ddf60b3'
d=p.open(sys.argv[1]);pg=d[15]
tree=cKDTree(m.colormaps['viridis'](np.arange(256))[:,:3]*255.)
out={}
for k,i in enumerate([4,3,7,5,1,8,2],1):
 obj=pg.get_images()[i]
 im=p.Pixmap(d,obj[0]);arr=np.frombuffer(im.samples,np.uint8).reshape(im.height,im.width,im.n)
 assert arr.shape==(1062,1013,3)
 y=(73.+(np.arange(96)+.5)*924./96).astype(int)
 distance,r=tree.query(arr[y,88:864,:])
 r[(distance>5)]=-1
 print(k,(r<0).mean())
 out[str(k)]=r.reshape(6,16,-1).astype(np.int16)
np.savez_compressed('panels.npz',**out)
