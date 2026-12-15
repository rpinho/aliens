"""Prespecified pass/fail calibration and alternate frequency checks."""
from challenge import *
def inject(allap,off,picks):
 # The nearest three-channel control also receives the full synthetic power.
 # The same injection is present at the target and (when present) the controls.
 assert len(off)==12097 and off[0]==0 and len(shifts)==3011
 rng=np.random.default_rng(80517)
 allow=off[(abs(off)>=64)&(abs(off)<=5500)]
 trials=rng.choice(allow,2048,replace=False)
 assert len(set(trials))==len(trials)
 order=np.argsort(off);assert np.all(np.diff(off[order])==1)
 idx=order[trials+6048]
 val=allap.sum(1)
 counts=np.zeros(3,int)
 for i,b in zip(idx,trials):
  origin=val[:,i];q=picks.sum(1).copy();q[:,0]=origin
  counts[0]+=stats(q)[3]
  u=q.copy();u[:,0]+=32
  mask=np.abs(shifts-b)<=1
  u[:,mask]+=32
  counts[1]+=stats(u)[3]
  # randomize each injected integration independently, avoiding the central candidate
  rr=rng.choice(allow,(3,16))
  q[:,0]+=2*(abs(rr-b)<=1).sum(1)
  for k in range(3):
   a=np.bincount(rr[k]+6049,minlength=12099)
   q[k,1:]+=2*(a[shifts[1:]+6048]+a[shifts[1:]+6049]+a[shifts[1:]+6050])
  counts[2]+=stats(q)[3]
 return dict(null=int(counts[0]),injected=int(counts[1]),scrambled=int(counts[2]),n=len(trials),pass_gate=bool(counts[1]>=1946 and max(counts[0],counts[2])<=20))
def overlap(y):
 a=np.load('snippet.npz',allow_pickle=False)
 s=a['y'];b=70989568-(70992297-8192)
 assert s.shape==(6,16,4096)
 out={}
 for k in range(-2,3):
  q=y[6:12,:,b+k:b+k+s.shape[2]]
  out[k]=[(q[j]==s[j]).sum().item()for j in range(6)]
 return out
def pointing():
 h=[s['header']for s in read('headers')]
 ra=np.radians([v['src_raj']*15 for v in h])
 de=np.radians([v['src_dej']for v in h])
 a=np.stack([np.cos(de)*np.cos(ra),np.cos(de)*np.sin(ra),np.sin(de)],axis=1)
 sep=np.degrees(2*np.arcsin(np.linalg.norm(a-a[6],axis=1)/2))
 assert max(sep[sets['training']])<.5
 assert min(sep[sets['off']])>.2
 return sep.tolist()
def run():
 t,y=data();z=standard(y[6:12].astype(float))
 out,a,b,c=compare(z,t[6:12],shifts)
 out['calibration']=inject(a,b,c)
 out['exact_pixels_per_scan']=overlap(y);out['separation_deg']=pointing()
 r=[v for v in csv.DictReader(open('tests.csv')) if v['model']=='linear' and v['sequence']=='off']
 assert len(r)==1 and abs(float(r[0]['score'])-out['primary']['score'])<.00001
 assert int(r[0]['ge'])==out['primary']['ge']
 print(out);Path('robustness.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':run()
