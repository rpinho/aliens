from input import *
import direct as D
def colors(a,idx,method):
 left={r['source']:r for r in a if int(r['frame'])==idx}
 right={r['source']:r for r in a if int(r['frame'])==idx+4}
 pairs={}
 for sid in sorted(set(left)&set(right)):
  q,z=left[sid],right[sid]
  if abs(float(q['mjd'])-float(z['mjd']))*86400>1:continue
  if (abs(float(D.G[sid]['bp_rp'])-1.3538151)>.5 or min(float(q['peak_snr']),float(z['peak_snr']))<=15):continue
  w,u=float(q['wavelength']),float(z['wavelength'])
  bb=lambda t:t**-3/np.expm1(14387.76877/t/4500)
  pairs[sid]=float(z[method])/float(q[method])*bb(w)/bb(u)
 return pairs
def calibrate():
 D.cut(folder,folder,False,False);D.measure(False,False)
 rows=read('controls.csv');out=[]
 assert D.ID not in {r['source']for r in rows}
 for i in [1,2,3]:
  for m in ['aperture','epsf']:
   q=colors(rows,i,m)
   v=np.array(list(q.values()));n=len(v)//2
   center=np.median(v[:n]);hold=v[n:]/center
   sim=np.random.default_rng(802+i).choice(hold,8192)
   out.append(dict(frame=i+1,method=m,train=n,test=len(hold),center=center,maxhold=max(hold),nfalse=sum(hold>1.5),false=np.mean(sim>1.5),power=np.mean(sim*2>1.5),reverse=np.mean(sim*.5>1.5)))
 write('control.csv',out)
 ok=all(r['test']>=10 and r['false']<.01 and r['power']>.90 and r['reverse']<.01 for r in out if r['frame']in [2,4])
 print(ok)
 Path('gate.txt').write_text(str(ok)+'\n')
if __name__=='__main__':calibrate()
