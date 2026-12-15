from evaluate import *
from short import bridge
def change(original,mode,selected):
 data=[q.copy() for q in original]
 a=data[2];rows=read('candidate.csv')
 old=a[np.argmin(abs(a[:,7]-61069.66197))].copy()
 assert abs(old[7]-61069.66197)<1e-5
 new=[]
 for tag in selected:
  j=int(tag)-1
  blue,red=[next(q for q in rows if int(q['frame'])==k)for k in [j,j+4]]
  z=old.copy()
  assert abs(float(blue['mjd'])-float(red['mjd']))*86400<1.
  z[7]=float(blue['mjd'])
  z[:2]=[float(u['wavelength'])for u in [blue,red]]
  z[9:11]=[float(u[mode])for u in [blue,red]]
  new.append(z)
 data[2]=np.vstack([a[abs(a[:,7]-61069.66197)>1e-5],*new])
 return data
def run(case):
 mode,selected,factor=case
 d=change(templates[mode],mode,selected)
 x,w,f,p=samples(d)
 t,r,b=bounds(w,f,factor)
 out=[];high=[];lower=[]
 for idx,(ti,ri) in enumerate(zip(t,r)):
  test=system(x,w,f,ti,ri,factor,'PS1')
  q=test(.1)
  if q is None:continue
  lower.append(q[0])
  if q[1].max()>.1:q=test(.1,False)
  if q is None:continue
  assert q[1].max()<=.100001
  high.append(q[0])
  if q[0]==min(high):best=(q[0],q[2],ti,ri)
 if high:
  lim,v,ti,ri=best
  z=np.r_[x,optical_obs()[0]];n=len(z)
  for j in np.argsort(z):out.append(dict(method=mode,frames=selected,factor=factor,T=temps[ti],rv=rv[ri],speed=lim,time=z[j],lnscale=v[j],ebv=v[n+j]))
 return dict(method=mode,frames=selected,factor=factor,n=len(x),available=len(t),lower=min(lower,default=np.inf),upper=min(high,default=np.inf),possible025=sum(k<=.25 for k in lower),certified025=sum(k<=.25 for k in high)),out
def main():
 global templates
 assert Path('revised.txt').read_text().strip()=='True'
 d=inputs(True)[ID]
 templates={'aperture':d,'epsf':profile(d)}
 usable=''.join(str(i)for i in [2,3,4]if sum(int(q['frame'])==i for q in read('contrast.csv'))==2)
 cases=[(m,s,f)for m in templates for s in ['2','3','4','24','234']if set(s)<=set(usable)for f in [1.25,1.30]]
 a=[];b=[]
 for case in cases:
  q,z=run(case)
  print(q,flush=True);a.append(q);b+=z
 write('models.csv',a);write('paths.csv',b)
if __name__=='__main__':main()
