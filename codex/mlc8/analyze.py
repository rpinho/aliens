from method import *
from pathlib import Path
import json,csv,re,hashlib
read=lambda k:json.loads(Path(k+'.json').read_text())
def dump(name,results,cols):
 with open(name+'.csv','w')as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(cols.split());w.writerows(results)
grid=1926269531.25+70992297*df
sets={'training':[6,8,10],'off':[7,9,11],'early':list(range(6)),'late':list(range(12,18))}
def data():
 ids={r['id']:r for r in read('times')['data'] if r['url'].endswith('0000.h5')}
 assert sorted(ids)[1:19]==list(range(72331,72366,2))
 a=read('headers');y=np.load('window.npz')['y']
 assert len(a)==18 and y.shape==(18,16,16384) and np.isfinite(y).all() and y.min()>0
 times=[]
 for i,(scan,v) in enumerate(zip(a,y)):
  r=ids[scan['id']];h=scan['header'];fn=r['url']
  assert scan['id']==72331+2*i and scan['sha']==hashlib.sha256(v.tobytes()).hexdigest()
  assert h['source_name']==r['target'] and (h['source_name']=='HIP62207')==(i in sets['training'])
  assert abs((h['tstart']-r['mjd'])*86400)<2 and h['tsamp']==dt and abs(h['foff']*1e6-df)<1e-10
  t=int(re.search(r'guppi_57543_(\d+)_',fn)[1]);times.append(t)
  assert abs((h['tstart']-57543)*86400-t)<.001 and int(re.search(r'_(\d{4})\.gpuspec',fn)[1])==27+i
  assert round((1724970630.-h['fch1']*1e6)/df)==70992297
 assert times[6]==8647 and times[10]==10165
 print('sum bytes',sum(r[1]for s in a for r in s['reads']))
 return np.array(times)-times[6],y
def run():
 t,y=data();train=sets['training'];on=t[train]
 z=standard(y.astype(float))
 v,b,r=search(z[train],13)
 f=b[:,6]*df;local=r[:,6];peaks=v[:,6]
 wins=(v>=peaks[:,None]).sum(-1)-1
 slope,err,same=fit(on,f,local)
 passed=bool(np.all((wins==0)&(peaks>10))and same)
 fitf=f.mean()+slope*(t[:,None]+x-on.mean())
 q=np.polyfit(on,f,2)
 qfit=np.polyval(q,t[:,None]+x)
 out=[];tests=[];details=[];headers=read('headers')
 for i,j in enumerate(train):
  out.append([27+j,headers[j]['id'],int(on[i]),round(grid+f[i],5),round(local[i],3),round(peaks[i],4),int(wins[i]),round(np.max(np.delete(v[i],6)),4),round(fitf[j].mean()-f[i],5)])
 dump('peaks',out,'scan id dt_s hz drift score control_ge control_max line_error_hz')
 print(out,passed,'slope, err',slope,err)
 # Published rates applied at Margot start, with the archive tstart as the zero
 nominal=1724970630.-grid
 for label,w,p in [('linear',3,fitf),('narrow',1,fitf),('wide',5,fitf),('minus',3,fitf-df),('plus',3,fitf+df),('reverse',3,fitf[:,::-1]),('quadratic',3,qfit),('margot',3,nominal+.138*(t[:,None]+x+8*dt)),('negative',3,nominal-.126*(t[:,None]+x+8*dt))]:
  m=ap(z,p,w)
  for name,ii in sets.items():
   s,k,n,g,sub=stats(m[ii])
   tests.append([label,name,round(s,5),k,n,g])
   if label=='linear':print(tests[-1],sub)
   for j,score in zip(ii,sub):
    details.append([label,name,j+27,headers[j]['header']['source_name'],t[j],round(grid+p[j].mean(),5),round(score,5),int((m[j,1:]>=m[j,0]).sum())])
 dump('tests',tests,'model sequence score ge n score_gate_only')
 dump('scans',details,'model sequence scan target dt_s hz score ge')
 raw=dict(training_pass=passed,line_hz_per_s=float(slope),worst_miss_hz=float(err),quadratic_hz_s2=float(q[0]))
 Path('decision.json').write_text(json.dumps(raw,indent=2)+'\n')
if __name__=='__main__':run()
