import numpy as np, csv,hashlib
from pathlib import Path
p=Path('../alien_follow/pack.npz')
d=np.load(p)
o={}
for r in list(csv.DictReader(open('../alien_follow/deliver/targets.csv')))[:4]:
 e=r['exp']; i,=np.where(d[e+'TARGETID']==int(r['target']))[0]; assert d[e+'FIBER'][i]==int(r['fiber'])
 for k in ['FLUX','IVAR','R','MASK']:o[e+k]=d[e+k][i].astype(float)
 o[e+'WAVE']=d[e+'WAVE'].astype(float)
 hp=r['hp']
 for a,b in zip(['WAVE','FLUX','IVAR','R','MASK'],['WAVELENGTH','FLUX','IVAR','RESOLUTION','MASK']):
  o[hp+a]=d[hp+'Z_'+b]
np.savez_compressed('data.npz',**o)
print(hashlib.sha256(p.read_bytes()).hexdigest())
