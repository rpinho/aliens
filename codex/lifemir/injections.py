from astrometry import *
Z=np.load('blank.npz')['a'].astype(float)
def blank(i,e):
 js,d,v,r,noise,A=dataset(i,e,3)
 rng=np.random.default_rng(9533+e)
 # Many shifted positions share real sky pixels. Use 1024 probe centers then resample.
 n=1024
 angles=rng.uniform(0,2*np.pi,n)
 radius=np.sqrt(rng.uniform(35**2,135**2,n))
 dv=(np.stack([np.cos(angles),np.sin(angles)],1)*radius[:,None])
 allframes=[];missing=[]
 for j in js:
  offsets=np.round(dv@J[j,i].T).astype(int)
  centers=66+offsets
  ix,iy=(centers[:,None,:]+xy[None,:,:]).transpose(2,0,1)
  vals=Z[j,iy,ix]
  ok=np.isfinite(vals)
  good=ok.sum(1)>=72
  assert good.sum()>200
  # If the local blank patch runs off an edge, use a different random sky offset.
  missing.append(~good)
  vals[~good]=vals[rng.choice(np.where(good)[0],sum(~good))]
  # Fill isolated bad blank pixels using a local sky draw. Target masks are applied below.
  a,bad=np.where(~np.isfinite(vals))
  if len(a):
   for idx in np.unique(a):
    rr=vals[idx]
    rr[~np.isfinite(rr)]=rng.choice(rr[np.isfinite(rr)],sum(~np.isfinite(rr)))
  allframes.append(vals)
 B=np.stack(allframes)
 assert np.isfinite(B).all()
 return B/noise[:,None,None],np.array(missing),d,v,r,A
def trial(e):
 B,missing,d,v,r,A=blank(0,e)
 rng=np.random.default_rng(4721+e)
 n=8192
 first=np.where(~missing.any(0))[0]
 same=rng.choice(first,n) if len(first)>10 else rng.integers(0,1024,n)
 shuffle=rng.integers(0,1024,(len(B),n))
 rows=[]
 def template(radius,kind):
  a=model(np.linalg.norm(d-axis*radius,axis=-1),3,0,kind)
  u=project(a,A)*r[:,None]
  return u/np.linalg.norm(u)
 for radius in [np.linalg.norm(off),2.,4.]:
  for kind in ['gaussian','empirical']:
   t0,t1=(template(dist,kind)for dist in [0,radius])
   sep=np.linalg.norm(t1-t0)
   u=(t1-t0)/sep
   assert abs((t1*u).sum()-sep/2)<1e-8
   assert abs((t0*u).sum()+sep/2)<1e-8
   obs=(v*u).sum()
   z=np.einsum('fnp,fp->fn',B,u)
   for code,q0 in [('same',z[:,same].sum(0)),('shuffle',np.take_along_axis(z,shuffle,1).sum(0)),('normal',rng.standard_normal(n))]:
    for injection in ['gaussian','empirical']:
     delta=[(template(a,injection)*u).sum() for a in [0,radius]]
     for sn in [0.,5.7,25.]if not e else [0.,1.,5.7]:
      q0s=q0+sn*delta[0];q1s=q0+sn*delta[1]
      gate=np.quantile(q0s[:4096],.99,method='higher')
      rows.append(dict(e=e,radius=radius,kind=kind,inject=injection,background=code,snr=sn,coherent_windows=len(first),sep=sep,observed=obs,noise=np.std(q0),midpoint_on=np.mean(q0s<0),midpoint_off=np.mean(q1s>0),gate=gate,fp=np.mean(q0s[4096:]>gate),power=np.mean(q1s[4096:]>gate)))
 return rows
if __name__=='__main__':write('injections.csv',trial(0)+trial(1))
