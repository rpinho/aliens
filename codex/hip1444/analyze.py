from method import *
from pathlib import Path
import json,csv,re,hashlib
read=lambda k:json.loads(Path(k+'.json').read_text())
def dump(name,results,cols):
 with open(name+'.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(cols.split());w.writerows(results)
grid=1926269531.25+181196800*df
shifts=np.r_[0,np.arange(-4000,-99,10),np.arange(100,4001,10)]
def aperture(z,f,s):
 k=z.shape[-1]//2+np.rint((f-grid+s*x)/df).astype(int)
 vals=sum(z[:,np.arange(16)[:,None],k[:,None]+shifts+j]for j in [-1,0,1]).sum(1)/np.sqrt(48)
 return vals
def control():
 for i in (-768,767):
  v=np.zeros((1,16,1600));v[:,:,800+i]=4
  b,k,r=search(v);assert b[0,0]==16 and k[0,0]==i
  u=np.zeros_like(v);u[:,:,800+(768 if i>0 else -769)]=100
  assert search(u)[0][0,0]<8*100/4
 rng=np.random.default_rng(1503)
 z=np.zeros((1,16,10400),np.float32)
 for j in range(2048):
  f=grid+rng.uniform(-2100,2100);s=rng.uniform(-.3,.3)
  k=np.rint((f+(np.arange(16)-7.5)*dt*s-grid)/df).astype(int)+5200
  z.fill(0);z[0,np.arange(16),k]=3
  a=aperture(z,f,s);assert a[0,0]>6 and np.sum(a[0,1:]!=0)==0
  assert aperture(z,f+30,s)[0,0]==0
 print('2048 aperture recoveries, 0 at +30 Hz')
def run():
 ids={r['id']:r for r in read('times')['data'] if r['url'].endswith('0000.h5')}
 assert sorted(ids)==list(range(71121,71137,3))
 a=read('headers');y=np.load('window.npz')['y']
 assert y.shape==(6,16,49152) and np.isfinite(y).all() and y.min()>0
 times=[]
 for i,(scan,data) in enumerate(zip(a,y)):
  r=ids[scan['id']];h=scan['header'];fn=r['url']
  assert scan['id']==71121+3*i and scan['sha']==hashlib.sha256(data.tobytes()).hexdigest()
  assert h['source_name']==r['target'] and (h['source_name']=='HIP1444')==(i%2==0)
  assert abs((h['tstart']-r['mjd'])*86400)<2 and h['tsamp']==dt and abs(h['foff']*1e6-df)<1e-10
  t=int(re.search(r'guppi_57522_(\d+)_',fn)[1]);times.append(t)
  assert abs((h['tstart']-57522)*86400-t)<.001 and int(re.search(r'_(\d{4})\.gpuspec',fn)[1])==3+i
  assert round((1412485550.-h['fch1']*1e6)/df/512)*512==181196800
 assert times[0]==55365
 t=np.array(times)-times[0];on=t[::2]
 z=standard(y.astype(float));references=read('reference')
 out=[];related=[];details={}
 print('sum bytes',sum(r[1]for s in a for r in s['reads']))
 for width in [1,3]:
  v,b,r=search(z[::2],21,width)
  f=b[:,10]*df;local=r[:,10];peaks=v[:,10]
  wins=(v>=peaks[:,None]).sum(-1)-1
  slope,err,same=fit(on,f,local)
  holds=f[0]-.071*on-f
  for i in range(3):
   out.append([a[2*i]['id'],width,int(on[i]),round(grid+f[i],5),round(local[i],3),round(peaks[i],4),int(wins[i]),round(np.max(np.delete(v[i],10)),4),round(holds[i],5)])
   if width==1:
    for j,(fr,dr) in references.items():
     close=abs(grid+f[i]-fr)<=30 and abs(local[i]-dr)<=.03
     related.append([a[2*i]['id'],j,round(grid+f[i]-fr,5),round(local[i]-dr,5),int(close)])
  passed=bool(np.all((wins==0)&(peaks>8))and same)
  d=dict(pass_all=passed,drift=float(slope),peak_error=float(err),printed_law=bool(np.max(abs(holds))<2*abs(df)))
  if width==1 and passed:
   score,k,u=predict(z[1::2],t[1::2],on,f,slope)
   d.update(off_joint=float(score),rank=int(k),off_values=u.tolist(),off_pass=bool(score>3 and k<=8 and (u>0).sum()>=2))
  details[width]=d
 dump('peaks',out,'id width dt_s hz drift score control_ge control_max printed_error')
 dump('pairs',related,'id earlier_index difference_hz difference_hz_s close')
 aps=[]
 for j,(fr,dr)in references.items():
  vals=aperture(z,fr,dr)
  for row,r0 in zip(a,vals):aps.append([row['id'],j,round(r0[0],4),int(np.sum(r0[1:]>=r0[0])),len(r0)-1])
 dump('aperture',aps,'id earlier_index score equal_higher controls')
 print(out,details,'near',sum(i[-1] for i in related))
 Path('result.json').write_text(json.dumps(details,indent=2)+'\n')
if __name__=='__main__':control();run()
