from method import *
from pathlib import Path
import json
def scores(z,t,width=3):
 # first sample at t[0]-7.5*dt, interpolate from reference epoch at first scan midpoint
 n=z.shape[-1];u=(t[:,None]+x)*(-.071)/df
 q=np.rint(u).astype(int)
 r=np.zeros((len(t),10241));center=n//2
 for j in range(len(t)):
  for k in range(16):
   for b in range(-width//2+1,width//2+1):
    i=center+q[j,k]+b
    r[j]+=z[j,k,i-5120:i+5121]
 return r/np.sqrt(16*width)
def check(r):
 v=5120-768+(r[0,5120-768:5120+768]+r[2,5120-768:5120+768]).argmax()
 idx=v+np.r_[np.arange(-4096,-16),np.arange(17,4097)]
 on=r[::2,v];higher=int((r[4,idx]>=r[4,v]).sum())
 d=dict(channel=int(v-5120),on=on.round(4).tolist(),n_higher=higher,passed=bool(on.min()>6 and higher==0))
 if d['passed']:
  q=r[1::2].sum(0)/np.sqrt(3)
  rank=int((q[idx]>=q[v]).sum())
  vals=r[1::2,v]
  d.update(off=vals.round(4).tolist(),joint=float(q[v]),rank=rank,off_pass=bool(q[v]>3 and rank<=8 and (vals>0).sum()>=2))
 return d
def control():
 rng=np.random.default_rng(117552);count=np.zeros(5,dtype=int)
 # unit Gaussian noise on matched filtering outcomes, plus independent planted off-target cases
 for i in range(2048):
  r=rng.standard_normal((6,10241));k=5120+rng.integers(-768,768)
  count[0]+=check(r)['passed']
  a=r.copy();a[::2,k]+=12;d=check(a);count[1]+=d['passed'];count[2]+=d.get('off_pass',False)
  a[1::2,k]+=6;count[3]+=check(a).get('off_pass',False)
  a[4]=np.roll(a[4],rng.integers(30,1000));count[4]+=check(a)['passed']
 print('noise,ON only, false OFF, paired, shifted',count)
 assert count[0]+count[4]<3 and count[1]>=2045 and count[2]<=12 and count[3]>=2045
 # Independently assemble 2048 tracks on the printed drift and verify signs from start epochs
 t=np.array([0,398,795,1189,1584,1981])
 z=np.zeros((6,16,10500),np.float32)
 for j in range(2048):
  k=rng.integers(-768,768)
  idx=5250+k+np.rint(.071*(t[:,None]+np.arange(16)*17.986224128-7.5*17.986224128)/2.835503418452676).astype(int)
  z.fill(0);z[np.arange(6)[:,None],np.arange(16),idx]=5
  v=check(scores(z,t))
  assert abs(v['channel']-k)<=1 and v['off_pass']
 print('trajectory injections 2048')
def run():
 h=json.loads(Path('headers.json').read_text())
 t=np.array([s['header']['tstart']for s in h]);t=(t-t[0])*86400
 y=np.load('window.npz')['y'];z=standard(y.astype(float));v=check(scores(z,t))
 result={'fixed':v}
 if v['passed']:
  # Report alternative widths at the primary location without retraining
  for w in [1,5]:
   r=scores(z,t,w);k=v['channel']+5120
   result[str(w)]=r[:,k].round(4).tolist()
 print(result)
 Path('fixed.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':control();run()
