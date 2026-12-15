from open_joint import *
from scipy.stats import beta
def check():
 rng=np.random.default_rng(815343);n=32768
 W=wisetable()
 A=table(read('field_sky'))
 e=read('epsf')
 out=[]
 for gate in read('gate'):
  m=gate['m'];mw=gate['mw'];split=gate['split']
  q=[r for r in e if r['mode']==m and r['split']==split and r['case']=='null'and (mw=='none'or r['source']in W)]
  assert len(q)==int(gate['n'])
  J=mw=='moment';a=[];b=[];cl=[];w=[];y=[]
  for row in q:
   s=row['source'];g=A[s,m]
   u=measure(g,split)[-1]
   assert max(abs(u-[float(row[c])for c in ('C','T','C','F')])*np.array([1.,1.,0.,1.]))<1e-6
   use=arr(g,'untouched')==1 if split=='unused'else np.ones(len(g),bool)
   if mw=='none':
    fn=coeff(g,split)[2];h=fn(arr(g,'along'))[0];c=fn(arr(g,'across'))[0]
    assert abs(h-float(row['H']))<1e-6
    y.append([h,c])
   else:
    eta,d,r=W[s];a.append(eta[int(J)]);b.append(d[int(J)]);cl.append(r);w.append(u[1]);y.append([u[0],u[2]])
  y=np.array(y);j=rng.integers(len(q),size=n);l=rng.integers(len(q),size=n);phi=rng.uniform(-np.pi,np.pi,n)
  v=np.stack([np.cos(phi),np.sin(phi)],axis=1)
  if mw!='none':
   a,b,cl,w=map(np.array,(a,b,cl,w))
   f=lambda j,l:.6*a[j]+.4*(b[j]-y[l])/(w[l]-cl[j])[:,None]
   own=f(np.arange(len(q)),np.arange(len(q)))
   pair=f(j,l)
   assert np.max(abs(f(j,j)[:,0]-own[j,0]))<1e-10
   # Inject constant stationary spot at a random absolute sky coordinate, random gain, unknown background offsets.
   R=rng.uniform(-.5,1.5,n);gain=rng.uniform(-1,1,n)
   b1=b[j,0]+gain*(R-cl[j]);y1=y[j,0]+gain*(R-w[j])
   x=.6*(a[j,0]+gain)+.4*(b1-y1)/(w[j]-cl[j])
   assert np.max(abs(x-own[j,0]-gain))<1e-12
  else: own=y;pair=y[l]
  assert np.sum(own[:,0]>.5)==int(gate['fp'])
  z=np.sum(v*own[j],axis=1)
  n0=len(q);h=round(float(gate['fixed'])*n0)
  out.append(dict(mode=m,mw=mw,split=split,n=n,upperfp=beta.ppf(.95,int(gate['fp'])+1,n0-int(gate['fp'])),lowerhit=beta.ppf(.05,h,n0-h+1),rotate=np.mean(z>.5),pair=np.mean(pair[:,0]>.5),cross=np.mean(own[:,1]>.5),ideal=np.mean(z>-.5),reverse=np.mean(z>1.5)))
 save('scramble',out)
 zeps=read('referee')
 test=[r for r in zeps if r['cut']=='unused'and r['sample']=='target'][0]
 assert int(test['hold_count'])==8 and float(test['maee'])<.03
 assert len(read('joint'))==sum(int(r['allow'])for r in read('gate'))
 for r in read('joint'):
  assert (r['m']=='epsf')==(float(r['S'])<.5)
  assert abs(float(r['S'])-(.6*float(r['eta'])+.4*float(r['L'])))<1.e-8
  assert r['mw']!='none'
if __name__=='__main__':check()
