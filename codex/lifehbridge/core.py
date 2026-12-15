import csv, math, collections
from pathlib import Path
import numpy as np
from astropy.io import fits
from scipy.spatial import cKDTree
ID='5628404318169472'
def read(f):return list(csv.DictReader(open(f+'.csv')))
def write(f,r):
 with open(f+'.csv','w')as out:
  w=csv.DictWriter(out,fieldnames=list(r[0]),lineterminator='\n');w.writeheader()
  for x in r:w.writerow({k:'%.10g'%v if isinstance(v,(float,np.floating))else v for k,v in x.items()})
def xyz(a):
 a,d=np.deg2rad(a).T
 return np.column_stack([np.cos(a)*np.cos(d),np.sin(a)*np.cos(d),np.sin(d)])
def pos(g,yr):
 a,d=float(g['ra']),float(g['dec'])
 return [a+float(g['pmra'])*(yr-2016)/3.6e6/np.cos(np.deg2rad(d)),d+float(g['pmdec'])*(yr-2016)/3.6e6]
def cone(a):return np.deg2rad(a/3600)
def match():
 G={r['source_id']:r for p in ['validation_gaia','target_reference']for r in read(p)}
 A=read('allwise')
 tree=cKDTree(xyz(np.array([[float(q['ra']),float(q['dec'])]for q in A])))
 sources=sorted(set(x['source']for x in read('field'))|{ID})
 coords=np.array([pos(G[s],2010.5)for s in sources])
 d,j=tree.query(xyz(coords),k=2)
 out={}
 for k,s in enumerate(sources):
  if d[k,0]>cone(1.5)or d[k,1]<=cone(10):continue
  q=A[j[k,0]]
  if q['cc_flags'][:2]!='00'or q['nb']!='1'or q['ext_flg']!='0'or not q['w2snr']or float(q['w2snr'])<15:continue
  if not float(q['w1mpro'])>8 or not float(q['w2mpro'])>7:continue
  out[s]=dict(source=s,wise=q['designation'],arc=d[k,0]/cone(1),nearest=d[k,1]/cone(1),w1=float(q['w1mpro']),w2=float(q['w2mpro']),color=float(G[s]['bp_rp']))
 assert len(set(x['wise']for x in out.values()))==len(out)
 assert out[ID]['wise']=='J025411.56+055258.2'
 rng=np.random.default_rng(135755);n=16384
 c=coords[rng.integers(len(coords),size=n)];theta=rng.uniform(-np.pi,np.pi,n);r=rng.uniform(30,180,n)/3600
 c[:,0]+=r*np.cos(theta)/np.cos(np.deg2rad(c[:,1]));c[:,1]+=r*np.sin(theta)
 z,_=tree.query(xyz(c),k=2)
 write('matchlog',[dict(all=len(sources),unique=np.sum((d[:,0]<=cone(1.5))&(d[:,1]>cone(10))),clean=len(out),shifted=n,chance=np.sum((z[:,0]<=cone(1.5))&(z[:,1]>cone(10))))])
 write('matches',list(out.values()))
 return out
def rsr(b):
 w,r,_=np.loadtxt('W%d.txt'%b).T
 z=r/w*np.gradient(w);z[[0,-1]]*=.5;z/=z.sum()
 return w,z
def cal(b):
 f=fits.getdata('vega.fits');w,z=rsr(b);a=w*1e4
 return np.interp(a,f['WAVELENGTH'],f['FLUX'])@ (a*a/2.99792458e18*1e26*z)
W=[rsr(k)for k in [1,2]];Z=np.array([cal(b)for b in [1,2]])
Q=1e9*(6.15/206264.806247)**2
modes=['aperture','epsf']
def samples(target=False):
 cand=collections.defaultdict(list)
 for r in read('object'if target else'field'):
  assert (r['source']==ID)==target
  if int(r['detector'])==3 or float(r['peak_snr'])<15:continue
  cand[r['source']].append([float(r[k]) for k in ['wavelength','aperture','epsf','mjd']])
 return {s:np.array(sorted(v)) for s,v in cand.items()}
def supports(a,b):
 lo,hi,x,y=[(2.65,3.95,2.95,3.60),(3.95,5.07,4.25,4.80)][b-1]
 z=a[(a[:,0]>=lo)&(a[:,0]<=hi),0]
 return len(z)>=6 and z[0]<=x and z[-1]>=y
def synth(a,b,slope=0,method='interp'):
 # Treat catalog point estimates as Fnu. Constant edges except specified red-side slope.
 lam,z=W[b-1]
 q=np.log(lam);x=np.log(a[:,0]);y=np.log(a[:,1:3]*Q)
 if method=='interp':p=np.stack([np.interp(q,x,v)for v in y.T])
 elif method=='poly':
  sel=(a[:,0]>=2.65)&(a[:,0]<=3.95) if b==1 else (a[:,0]>=3.95)&(a[:,0]<=5.07)
  p=np.stack([np.polyval(np.polyfit(x[sel],v[sel],2),np.clip(q,x[sel].min(),x[sel].max()))for v in y.T])
 else:raise ValueError
 p+=np.maximum(0,q-x.max())*slope
 return np.exp(p)@z
def bundle(A,target=False):
 obs=[]
 for s,a in samples(target).items():
  if s not in A:continue
  for b in [1,2]:
   if not supports(a,b):continue
   m=A[s]['w%d'%b];old=Z[b-1]*10**(-.4*m)
   wave,z=W[b-1]
   for method in ['interp','poly']:
    for slope in [-2,0,2]:
     F=synth(a,b,slope,method)
     for j,k in enumerate(modes):
      obs.append(dict(source=s,b=b,mode=k,method=method,slope=slope,old=old,pred=F[j],ratio=F[j]/old,minwave=a[0,0],maxwave=a[-1,0],lost=z[(wave>a[-1,0])|(wave<a[0,0])].sum()))
 return obs
if __name__=='__main__':
 A=match();V=bundle(A)
 write('standards',V)
 print('zero',Z,'control count',len(A),collections.Counter(r['b']for r in V if r['mode']=='epsf'and r['method']=='interp'and r['slope']==0))
