from method import *
from pathlib import Path
import json,hashlib,csv,re
def run():
 rows=json.loads(Path('times.json').read_text())['data']
 ids={r['id']:r for r in rows if r['url'].endswith('0000.h5')}
 assert sorted(ids)==list(range(70381,70400,3)) and ids[70399]['target']=='HIP98192'
 a=json.loads(Path('headers.json').read_text());y=np.load('window.npz')['y']
 assert y.shape==(6,16,49152) and np.all(np.isfinite(y)) and y.min()>0
 ctr=150881280;reference=1498445150.
 for i,(scan,data) in enumerate(zip(a,y)):
  r=ids[scan['id']];h=scan['header'];fn=r['url']
  assert scan['id']==70381+3*i and scan['sha']==hashlib.sha256(data.tobytes()).hexdigest()
  assert h['source_name']==r['target'] and (h['source_name']=='HIP99572')==(i%2==0)
  assert abs((h['tstart']-r['mjd'])*86400)<2
  assert h['tsamp']==dt and abs(h['foff']*1e6-df)<1e-10
  assert int(re.search(r'_(\d{4})\.gpuspec',fn)[1])==9+i
  grid=h['fch1']*1e6+ctr*df
  assert abs(grid-reference)<4 and ctr%512==0
  assert abs(ctr-round((reference-h['fch1']*1e6)/df/512)*512)==0
 t=(np.array([s['header']['tstart']for s in a])-57514.)*86400+8*dt
 t-=t[0];z=standard(y.astype(float));on=t[::2]
 print('read bytes',sum(row[1] for scan in a for row in scan['reads']))
 print('offset of grid from reference',grid-reference)
 rows=[]
 for w in (1,3):
  v,b,r=search(z[::2],21,w)
  f=df*b[:,10]
  m,err,same=fit(on,f,r[:,10])
  wins=(v>=v[:,10:11]).sum(-1)-1
  for i in range(3):
   rows.append([a[2*i]['id'],w,t[2*i],f[i]+grid-reference,r[i,10],v[i,10],wins[i],max(np.delete(v[i],10))])
   print(rows[-1])
  print('slope',m,'max_resid',err,'same',same)
  if w==1:
   passed=bool(np.all((wins==0)&(v[:,10]>8))and same)
   decision=dict(track_verified=passed,drift_hz_s=float(m),max_residual_hz=float(err))
   if passed:
    q,k,s=predict(z[1::2],t[1::2],on,f,m)
    decision.update(joint_score=float(q),exceedances=int(k),scores=s.tolist(),off_pass=bool(q>3 and k<=8 and (s>0).sum()>=2))
   print(decision)
 with open('peaks.csv','w') as h:
  c=csv.writer(h,lineterminator='\n');c.writerow(['id','width_bins','mid_time_s','offset_Hz','drift_Hz_s','score','control_ge','control_max']);c.writerows(rows)
 Path('decision.json').write_text(json.dumps(decision,indent=2)+'\n')
if __name__=='__main__':run()
