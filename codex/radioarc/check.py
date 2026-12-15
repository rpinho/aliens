from pathlib import Path
import sys
p=Path('../radionext')
if not p.exists():p=Path('../../radionext/src')
sys.path.insert(0,str(p.resolve()))
from evaluate import *
y=np.load('window.npz')['y']
h=json.loads(Path('headers.json').read_text())
for row,meta in zip(y,h):
 assert hashlib.sha256(row.tobytes()).hexdigest()==meta['sha']and meta['header']['tsamp']==dt and meta['header']['foff']==df/1.e6
assert y.shape==(2,16,16384) and (y>0).all()and np.isfinite(y).all()
z=m.standard(y.astype(float));t=mid(h)
tr=tracks(t)
X=mid(json.loads((p/'headers.json').read_text()))
D=(X-X[-1])*86400
u=(t[1]-X[-1])*86400+x
res=[2,3,4,6,6,7,6,7,6,5,5,5]
k1,k2=[np.rint(np.polyval(np.polyfit(D,res,n),u))for n in (1,2)]
rng=np.random.default_rng(169)
for i in range(2):
 k=tr['base' if i==0 else 'primary'][i].astype(int)+8192
 primary=k+(5 if i else 0)
 def power(ind):
  return sum(z[i,np.arange(16)[:,None],ind.astype(int)[:,None]+m.shifts+a]for a in [-1,0,1])
 def score(ind):
  q=power(ind);s=m.scale(q.sum(0));r=(q.sum(0)[1:]>=q[:,0].sum()).sum();n=(m.scale(q)>0).sum()
  return np.round(s,5),int(r),int(n),int(s>4 and r<=15 and n>=11)
 for label,model in ([('early',primary)] if i==0 else [('last',primary),('zero',k),('local',k+k1),('curve',k+k2)]):
  print(label,*score(model))
 q=power(primary)
 translations=rng.choice(np.r_[np.arange(-6000,-31),np.arange(32,6001)],4096,replace=False)
 def probe(T):
  return sum(z[i,np.arange(16)[:,None],T+a] for a in [-1,0,1])
 s=probe(primary[:,None]+translations)
 rotated=np.roll(primary,8)
 assert np.min(abs(primary-rotated))>=3
 rt=probe(rotated[:,None]+translations)
 def votes(y):
  ref=q[:,1:];s=ref.sum(0);med=np.median(s);thr=med+4*1.4826022185*np.median(abs(s-med))
  return int(((y.sum(0)>max(thr,np.sort(s)[-16]))&((y>np.median(ref,axis=1)[:,None]).sum(0)>=11)).sum())
 print('translated, inserted +4, rotated',votes(s),votes(s+4),votes(rt))
 assert votes(s+4)>3950
 row=probe(primary[rng.random((16,4096)).argsort(axis=0)])
 print('row shuffle >= measured',np.sum(row.sum(0)>=q[:,0].sum()))
def coord(t):
 a=t['header']
 return np.deg2rad([a['src_raj']*15,a['src_dej']])
a,b=coord(json.loads((old/'headers.json').read_text())[6])
for v in h:
 c,d=coord(v)
 print(v['header']['source_name'],round(float(np.rad2deg(np.arccos(np.sin(b)*np.sin(d)+np.cos(b)*np.cos(d)*np.cos(a-c)))),5))
print('minutes',round(float((t[1]-t[0])*1440),4))
