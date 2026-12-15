from pathlib import Path
import numpy as np,json,hashlib
df=-2.835503418452676
dt=17.986224128
x=(np.arange(16)-7.5)*dt
old=Path('../mlc8')
if not old.is_dir():old=Path('../../../outputs/alien-life/mlc8')
def mid(st):return np.array([a['header']['tstart']for a in st])
t0=mid(json.loads((old/'headers.json').read_text()))
f=np.array([101,85,68,51,35,19,-7,-46,-84])*df
L=np.polyfit((t0[np.r_[0:7,8,10]]-t0[6])*86400,f,1)
R=np.polyfit((t0[-4:]-t0[14])*86400,[5,10,14,18],1)
assert np.allclose(R,[.011356207985845208,5.285478606365896],atol=1e-8)
def tracks(t):
 l=np.polyval(L,(t[:,None]-t0[6])*86400+x)/df
 d=(t[:,None]-t0[14])*86400
 r=np.polyval(R,d+x)
 return dict(primary=np.rint(l)+np.rint(r),base=np.rint(l),once=np.rint(l+r),held=np.rint(l)+np.rint(np.polyval(R,d)))
if __name__=='__main__':
 a=json.loads(Path('times.json').read_text())['data']
 t=np.array([next(r['mjd']for r in a if r['id']==i) for i in range(72367,72390,2)])
 print('old',L,'correction',R,'net',L[0]+R[0]*df)
 print('schedule index offsets from middle, file catalog only')
 for i,k in tracks(t).items():print(i,k.astype(int).tolist())
