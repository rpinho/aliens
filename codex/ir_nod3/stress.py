import numpy as np,csv
from collections import defaultdict
def read(name):return list(csv.DictReader(open(name+'.csv')))
def save(name,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
target='5628404318169472'
controls=sorted({r['source']for r in read('control_coverage')})
def colored(rows):
 return {r['source_id']:float(r['bp_rp']) for r in rows if r['bp_rp'].strip() and np.isfinite(float(r['bp_rp']))}
assert colored([{'source_id':'a','bp_rp':''},{'source_id':'b','bp_rp':'nan'}])=={}
color=colored(read('validation_gaia')+read('target_reference'))
assert all(k in color for k in controls+[target])
assert len(controls)==96 and target not in controls
rng=np.random.default_rng(975249)
def prep(data):
 groups=defaultdict(list)
 for x in data:
  b=int(x['detector'])
  if b==3:continue
  t=float(x['mjd'])
  groups[x['source'],b].append([float(x[k]) for k in ['wavelength','epsf','aperture']]+[1 if t<61000 else 2 if t<61200 else 3])
 return {k:np.array(v) for k,v in groups.items()}
def brightness(data,ids,bounds,T,season):
 levels={}
 for key in ids:
  v=[]
  for b in [4,5,6]:
   z=data[key,b];lo,hi=bounds[b]
   mask=(z[:,0]>=lo)&(z[:,0]<=hi)&np.isfinite(z).all(axis=1)&(z[:,1:3]>0).all(axis=1)
   if season:mask&=z[:,3]==season
   p=z[mask]
   if len(p)<(3 if season else 4):break
   wave=p[:,0,None]
   v.append(np.median(p[:,1:3]*wave**3*np.expm1(14387.76877/(wave*T)),axis=0))
  if len(v)==3:levels[key]=np.array(v)
 return levels
def relative(x,allx,k,n):
 a=sorted([h for h in allx if h!=k],key=lambda h: (abs(color[k]-color[h]),h))[:n]
 norm=np.median([allx[h][1:]/allx[h][0] for h in a],axis=0)
 return x[1:]/x[0]/norm
def flag(r):return (r[...,0,:]>1.3)&(r[...,1,:]>1.6)
def test(r):
 idx=rng.integers(0,len(r),4096)
 z=r[idx]*np.exp(rng.normal(0,.01,(4096,2,2)))
 inject=flag(z*np.array([1.6,2.1])[:,None]).sum(axis=0)
 false=flag(z).sum(axis=0);real=flag(r).any(axis=1).sum()
 shuffled=z.copy();shuffled[:,1]=z[rng.permutation(len(z)),1]
 shuffled=flag(shuffled).sum(axis=0)
 assert flag(np.ones((2,2))/.5).all()
 return int(real),int(max(false)),int(max(shuffled)),int(min(inject)),bool(real<=1 and max(false)<41 and max(shuffled)<41 and min(inject)>=4056)
def main():
 rows=read('field')
 data=prep(rows)
 reduced=prep([dict(r,epsf=0,aperture=0) if r['detector']=='3' else r for r in rows])
 assert data.keys()==reduced.keys() and all(np.array_equal(v,reduced[k],equal_nan=True) for k,v in data.items())
 limits={b:np.quantile(np.concatenate([data[k,b][:,0] for k in controls]),[.1,.9]) for b in [4,5,6]}
 print('windows',limits)
 jobs=[];gates=[]
 for temp,season in [(4500,i) for i in range(4)]+[(4000,0),(5000,0)]:
  ref=brightness(data,controls,limits,temp,season)
  if len(ref)<(30 if season else 96):
   print('too few controls',temp,season,len(ref));continue
  for n in [1000,8]:
   r=np.array([relative(v,ref,k,n)for k,v in ref.items()])
   real,noise,shuffle,injected,ok=test(r)
   sample=dict(temp=temp,season=season,peers=min(n,len(ref)),references=len(r))
   gates.append(dict(**sample,positive=real,noise=noise,shuffle=shuffle,recovered=injected,passed=int(ok)))
   if ok:jobs.append((sample,n,ref,r))
 save('gates',gates)
 assert len([x for x in jobs if x[0]['temp']==4500 and x[0]['season']==0])==2
 obj=prep(read('object'));out=[]
 for sample,n,ref,r in jobs:
  d=brightness(obj,[target],limits,sample['temp'],sample['season'])
  if not d:print('insufficient visits',sample);continue
  result=relative(d[target],ref,target,n)
  for j,label in enumerate(['epsf','aperture']):
   out.append(dict(**sample,method=label,r54=result[0,j],r64=result[1,j],max54=r[:,0,j].max(),max64=r[:,1,j].max(),pass_both=int(flag(result)[j])))
 save('results',out)
 print('gates, passed, output rows',len(gates),len(jobs),len(out))
if __name__=='__main__':main()
