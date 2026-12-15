import numpy as np, csv, collections
def read(f):return list(csv.DictReader(open(f+'.csv')))
def save(f,rows):
 with open(f+'.csv','w',newline='')as fo:
  w=csv.writer(fo);w.writerows(rows)
def estimate(rows,curve=False):
 data=collections.defaultdict(list)
 for r in rows:
  b=int(r['detector']); t=float(r['mjd'])
  if b not in (4,5,6) or 61000<=t<61200:continue
  wave,psf,ap=map(float,(r['wavelength'],r['epsf'],r['aperture']))
  if not np.isfinite([wave,psf,ap]).all() or min(wave,psf,ap)<=0:continue
  if curve:
   def bb(T):return wave**-3/np.expm1(14387.76877/(T*wave))
   psf=ap=bb(4500)+70*bb(800)
  data[b,t>=61200].append([wave,psf,ap])
 bands=[]
 for b,center in zip([4,5,6],[2.90,4.05,4.70]):
  levels=[]
  for late in [False,True]:
   a=np.array(sorted(data[b,late]))
   if len(a)<4 or not a[0,0]<center<a[-1,0]:return
   x=np.log(a[:,0]/center)
   y=np.log(a[:,1:])
   levels.append((x,y,np.full(len(x),int(late))))
  x,y,shift=[np.concatenate(z) for z in zip(*levels)]
  bands.append(np.concatenate([np.linalg.lstsq(np.c_[np.vander(x,k),shift],y,rcond=None)[0][-1] for k in [2,3]]))
 return np.exp(np.array(bands[1:])-bands[0])
def joint(a):return (a>1.1).all(axis=(-1,-2))
def controls():
 ids=set(r['source'] for r in read('control_coverage')); assert len(ids)==96
 d=collections.defaultdict(list)
 for r in read('field'): d[r['source']].append(r)
 x={k:estimate(d[k])for k in sorted(ids)}
 v=np.array([a for a in x.values()if a is not None])
 r=np.array([a/np.median(np.delete(v,i,axis=0),axis=0) for i,a in enumerate(v)])
 rng=np.random.default_rng(125633)
 resampled=r[rng.integers(0,len(r),4096)]
 noisy=resampled*np.exp(rng.normal(0,.01,resampled.shape))
 shuffle=noisy.copy();shuffle[:,1]=noisy[rng.permutation(4096),1]
 counts=[int(joint(k).sum())for k in [r,resampled,noisy,shuffle,noisy*1.25]]
 print('qualified, field flags, random, noise, shuffle, recover',len(v),*counts)
 save('shared_controls',[['eligible','field','random','noise','shuffle','recovered'],[len(v),*counts]])
 return v,r,len(v)>=50 and max(counts[1:4])<=40 and counts[4]>=3892
if __name__=='__main__':
 v,r,ok=controls()
 if not ok:raise SystemExit('Calibration failed')
 a=read('object')
 assert set(i['source'] for i in a)=={'5628404318169472'}
 y=estimate(a)/np.median(v,axis=0)
 z=estimate(a,True)
 print('fixed wavelength change',y,'field maximum',r.max(axis=0),'static',z,'pass',joint(y)and(y>r.max(axis=0)).all())
 save('results',[['band','method','change','field_max','static_simulation']]+[[b+5,m,*[round(w[b,i],9)for w in [y,r.max(axis=0),z]]]for b in range(2)for i,m in enumerate(['linear_psf','linear_ap','quadratic_psf','quadratic_ap'])])
