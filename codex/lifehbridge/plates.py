from core import *
import json
Y,X=np.mgrid[-5:6,-5:6];R=X*X+Y*Y;inner=(np.maximum(np.abs(X),np.abs(Y))<=2)
def measure(im):
 ring=im[:,R>=4.3**2]
 good=(np.isfinite(ring).sum(1)>=20)&np.isfinite(im[:,4:7,4:7]).all((1,2))&(np.isfinite(im[:,inner]).sum(1)>=21)
 ix=np.flatnonzero(good)
 sky=np.nanmedian(ring[ix],axis=1)
 noise=np.nanmedian(np.abs(ring[ix]-sky[:,None]),axis=1)*1.4826
 peak=im[ix][:,R<=2].max(1)-sky
 snr=peak/np.maximum(noise,1.e-9)
 keep=(snr>=15)&(noise>0)
 sky=sky[keep];peak=peak[keep];ix=ix[keep]
 z=(im[ix][:,inner]-sky[:,None])/peak[:,None]
 mask=np.isfinite(z)
 z[~mask]=0
 ap=z.sum(1)*peak
 x=X[inner];y=Y[inner]
 par=np.tile([1.,0.,0.,1.,0.],(len(z),1))
 for _ in range(10):
  a,u,v,s,c=par.T[:,:,None]
  dx=x-u;dy=y-v;r2=dx**2+dy**2
  f=np.exp(-r2/(2*s**2));h=f*a/s**2
  jac=np.stack([f,h*dx,h*dy,h*r2/s,np.ones_like(f)],-1)*mask[...,None]
  j=jac.swapaxes(-1,-2)
  dp=np.linalg.solve(j@jac+np.eye(5)*1.e-8,j@(z-a*f-c)[...,None])[...,0]
  par+=np.clip(dp,-.4,.4)
  par[:,3]=np.clip(par[:,3],.35,2.)
 a,u,v,s,c=par.T
 fit=peak*2*np.pi*s*s*a
 valid=(s>=.65)&(s<=1.55)&(np.hypot(u,v)<=1.5)&(a>0)
 fit[~valid]=np.nan
 ap[ap<=0]=np.nan
 out=np.full((len(im),2),np.nan)
 out[ix,0]=ap;out[ix,1]=fit
 return out
def clean2022():
 R=[r for r in read('rawneo')if 59587<float(r['mjd'])<59594]
 out=[]
 for q in json.loads(Path('images.json').read_text()):
  if q['date']!='2022-01':out.append(True);continue
  t=[r for r in R if abs(float(r['mjd'])-q['mjd'])<2.e-5]
  assert len(t)<=1
  out.append(bool(t and t[0]['moon_masked']=='00'))
 return out
def frames(target=False):
 A=match();z=np.load('stamps.npz');s=z['ids'];pix=z['pix']
 obj=s[pix[:,1].astype(int)]
 cuts=clean2022()
 images=json.loads(Path('images.json').read_text())
 a=np.ones(len(obj),bool)if target else (obj!=ID)
 flux=measure(z['pieces'][a].astype(float));oid=obj[a];f=pix[a,0].astype(int)
 rows=[]
 for i,q in enumerate(images):
  b=q['b'];use=f==i;ids=oid[use]
  old=np.array([Z[b-1]*10**(-.4*A[k]['w%d'%b])for k in ids])
  for m,y in zip(['sum','gauss'],flux[use].T):
   ok=np.isfinite(y)&(ids!=ID)
   if ok.sum()<8:continue
   for s in np.flatnonzero(np.isfinite(y)&((ids==ID)==target)):
    good=ok&(ids!=ids[s])
    if good.sum()<8:continue
    scale=np.median(y[good]/old[good])
    rows.append(dict(source=ids[s],i=i,b=b,month=q['date'],clear=int(cuts[i]),method=m,n=good.sum(),scale=scale,flux=y[s]/scale))
 out=[]
 for key in [0,1]:
  d=collections.defaultdict(list)
  for r in rows:
   if key==1 and (r['month']!='2022-01'or not r['clear']):continue
   d[r['source'],r['b'],r['month'],r['method']].append(r['flux'])
  for (s,b,t,m),yy in sorted(d.items()):
   if len(yy)<2:continue
   z=np.median(yy)
   out.append(dict(source=s,b=b,month=t,method=m,clear=key,n=len(yy),flux=z,mag=-2.5*np.log10(z/Z[b-1]),mad=1.4826*np.median(abs(np.array(yy)-z))))
 save='object' if target else 'field'
 write('plate_'+save,rows);write('bins_'+save,out)
 return out
def validate():
 rng=np.random.default_rng(76445);binning=frames()
 bank=collections.defaultdict(dict)
 for r in binning:
  assert r['source']!=ID
  bank[r['month'],r['clear'],r['b'],r['method']][r['source']]=r['flux']
 eligible={(int(r['b']),r['mode'],r['method']) for r in read('gate')if r['passed']=='1'and r['slope']=='0'}
 generated=collections.defaultdict(dict)
 for r in read('standards'):
  h=int(r['b']),r['mode'],r['method']
  if r['slope']=='0'and h in eligible:generated[h][r['source']]=float(r['pred'])
 controls=[];direct=[]
 for (t,clear,b,m),sources in sorted(bank.items()):
  for (k,u,p),modern in sorted(generated.items()):
   if b!=k:continue
   shared=sorted(set(sources)&set(modern));n=len(shared)
   if n<3:continue
   ratio=np.array([modern[x]/sources[x]for x in shared])
   z=ratio/np.array([np.median(np.delete(ratio,i))for i in range(n)])
   q=z[rng.integers(n,size=65536)]
   null=(q>1.15).mean();inj=(q*1.25>1.15).mean()
   ok=int(n>=30 and null<.05 and inj>=.85)
   controls.append(dict(month=t,clear=clear,b=b,plate=m,mode=u,method=p,n=n,median=np.median(ratio),null=null,inj=inj,fp=np.sum(z>1.15),q05=np.quantile(z,.05),q95=np.quantile(z,.95),passed=ok))
   direct.extend(dict(month=t,clear=clear,b=b,plate=m,mode=u,method=p,source=s,ratio=w)for s,w in zip(shared,z))
 write('plate_gate',controls);write('plate_loo',direct)
 return controls
def results():
 gates=validate()
 assert any(r['passed'] for r in gates)
 bins=frames(True)
 current={(int(r['b']),r['mode'],r['method']):float(r['raw'])for r in read('modern')if r['slope']=='0'and r['group']=='all'}
 out=[]
 for g in gates:
  if not g['passed']:continue
  t=[r for r in bins if r['month']==g['month']and r['b']==g['b'] and r['method']==g['plate']and r['clear']==g['clear']]
  if not t:continue
  modern=current[g['b'],g['mode'],g['method']]
  match=t[0];q=modern/g['median']/match['flux']
  out.append(dict(month=g['month'],clear=g['clear'],b=g['b'],plate=g['plate'],n=match['n'],mode=g['mode'],method=g['method'],mag=match['mag'],scale=g['median'],ratio=q,down95=q*.95))
 write('plate_result',out)
if __name__=='__main__':results()
