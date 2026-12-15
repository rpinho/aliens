from pathlib import Path
import numpy as np,csv,math
from scipy.sparse import dia_matrix
from scipy.special import ndtr
from scipy.signal import fftconvolve
root=Path('..') if Path('../desi/epochs.npz').exists() else Path('../../outputs/alien-life')
def read(path):return list(csv.DictReader(open(root/path)))
def write(path,rows):
 with open(path,'w') as f:
  sw=csv.DictWriter(f,list(rows[0]));sw.writeheader();sw.writerows(rows)
star,neighbor=[r for r in read('imaging/sources10.csv') if r['line']=='8378.4' and r['obj'] in ['3971','3973']]
seasons=['124142','124035']
loc={r['exp']:r for r in read('desi/visits.csv')};atm={r['exp']:r for r in read('imaging/seeing.csv')}
def offsets(r):
 return np.array([(float(r['f_ra'])-float(star['ra']))*3600*math.cos(math.radians(float(star['dec']))),(float(r['f_dec'])-float(star['dec']))*3600])
pos=np.array([float(neighbor[s]) for s in ['east','north']])
print('companion',pos,'fiber positions',list(map(lambda k:offsets(loc[k]),seasons)))
D=dict(np.load(root/'desi/epochs.npz'));co=dict(np.load(root/'desi/coadds.npz'))
def fit(e,c,b,vel=30.43):
 w=co['31402'+b+'_WAVELENGTH'];f,iv,m,R=(D[e+b+k] for k in ['FLUX','IVAR','MASK','R'])
 ok=(m==0)&(iv>0)&np.isfinite(f);ok0=ok&(abs(w-c)<18)
 side=ok&(abs(w-c)>25)&(abs(w-c)<120)
 center=side.copy()
 for i in range(3):
  noise=(f-np.median(f[center]))*np.sqrt(iv.clip(0))
  center=side&(abs(noise)<3)
 cont=np.average(f[center],weights=iv[center])
 A=dia_matrix((R.astype(float),np.arange(5,-6,-1)),shape=(len(w),len(w))).tocsr()
 def kernel(x):
  s=x*vel/299792.458;y=w-x
  def ramp(z):return z*ndtr(z/s)+s*np.exp(-.5*(z/s)**2)/np.sqrt(2*np.pi)
  return A@((ramp(y+.8)-2*ramp(y)+ramp(y-.8))/.64)
 primary=kernel(c);cols=[np.ones(len(w)),w-c,primary]
 if 6230<c<6245:cols.append(kernel(6239.54 if c<6237 else 6234.87))
 B=np.stack(cols,axis=1)[ok0];weights=iv[ok0]
 cov=np.linalg.inv(B.T@(weights[:,None]*B));est=cov@(B.T@(weights*f[ok0]))
 assert (primary[ok0]@primary[ok0])/(primary@primary)>.90
 return est[2],np.sqrt(cov[2,2]),cont,est[0]
features=[(8378.04,'Z'),(6234.87,'R'),(6239.54,'R'),(8134.54,'Z'),(6473.70,'R'),(7262.98,'R')]
lines=[]
for c,b in features:
 for e in seasons:
  a,err,t,h=fit(e,c,b)
  lines.append(dict(exp=e,center=c,amp=a,se=err,side=t,local=h))
  print(e,c,round(a,3),round(err,3),round(t,3),round(h,3))
write('amplitudes.csv',lines)
def model(step,kind,beta,seeing_scale,offset,nuisance=0):
 grid=np.arange(-4,4+step/2,step);x,y=np.meshgrid(grid,grid)
 if kind=='extended':
  re=float(neighbor['radius']);src=np.exp(-1.678*np.hypot(x,y)/re);src/=src.sum()
 ans=[]
 for i,e in enumerate(seasons):
  seeing=float(atm[e]['seeing'])*seeing_scale
  shift=offsets(loc[e])*offset+np.array([0,nuisance*(1-2*i)])
  rsq=x*x+y*y
  psf=np.exp(-4*np.log(2)*rsq/seeing**2) if not beta else (1+rsq*(2**(1/beta)-1)*4/seeing**2)**(-beta)
  kernel=psf if kind=='compact' else fftconvolve(psf,src,mode='same')
  def aperture(s,p):return s[(x+p[0]-shift[0])**2+(y+p[1]-shift[1])**2<.75**2].sum()
  ans.append(aperture(kernel,pos)/aperture(psf,[0.,0.]))
 return ans
def penalty(r):
 z=[]
 for a,b in zip(lines[::2],lines[1::2]):
  u=a['amp']/a['side'];v=b['amp']/b['side']
  z.append((u-r*v)/math.hypot(a['se']/a['side'],r*b['se']/b['side']))
 return z[0],sum(t*t for t in z[1:]),sum(t*t for t in z)
results=[]
for kind in ['compact','extended']:
 for beta in [0,2.5,3.5,5.]:
  for scale,offset,nuisance in [(1,1,0),(.9,1,0),(1.1,1,0),(1,0,0),(1,1,-.05),(1,1,.05)]:
   a,b=model(.025,kind,beta,scale,offset,nuisance);pred=a/b
   z,other,both=penalty(pred)
   results.append(dict(kind=kind,beta=beta,scale=scale,offset=offset,extra=nuisance,first=a,second=b,pred=pred,residual=z,others=other,all=both))
   if scale==1 and offset==1 and nuisance==0:print(kind,beta,round(pred,3),round(z,3),round(other,3),round(both,3))
for row in results:
 if row['beta']==3.5 and row['offset']==row['scale']==1 and row['extra']==0:
  a,b=model(.0125,row['kind'],3.5,1,1)
  assert abs(a/b-row['pred'])<.01
print('aligned',penalty(1))
write('ratio.csv',results)
