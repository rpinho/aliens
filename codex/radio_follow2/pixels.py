from pathlib import Path
import pymupdf as m,numpy as np,sys,hashlib
p=Path(sys.argv[1])
print(hashlib.sha256(p.read_bytes()).hexdigest())
d=m.open(p)
panels={}
for i,x in enumerate(d[0].get_images()[:6]):
 im=m.Pixmap(d,x[0]);arr=np.frombuffer(im.samples,np.uint8).reshape(im.height,im.width,im.n)
 assert np.all(arr==arr[:,:,0,None])
 a=arr[:,:,0];panels[str(i)]=a
 print(i,len(np.unique(a)),a.shape,np.where(np.any(a[1:]!=a[:-1],axis=1))[0]+1,np.flatnonzero(np.any(a[:,1:]!=a[:,:-1],axis=0)).size+1)
np.savez_compressed('panels.npz',**panels)
