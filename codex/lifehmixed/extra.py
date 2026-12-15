from link import *
def refset():
 seen={}
 for name in ['field','object']:
  for r in read('d/'+name+'_wavelength'):
   seen[r['source'],r['frame']]=r
 rows=read('d/field_positions')+read('d/object_positions')
 frames=defaultdict(dict)
 for r in rows:
  if r['source']==ID:continue
  frames[r['method'],r['frame']][r['source']]=np.array([float(r['east']),float(r['north'])])
 g=defaultdict(list)
 for r in rows:
  k=r['source']
  if not (k in common or k==ID):continue
  j=r['frame'];p=seen[k,j];m=r['method']
  assert p['detector']==r['detector']and abs(float(p['mjd'])-float(r['mjd']))<.001
  refs=[v for other,v in frames[m,j].items() if k!=other]
  if len(refs)<10:continue
  Y=(np.array([float(r['east']),float(r['north'])])-np.median(refs,axis=0))@rot
  T=(float(p['mjd'])-57388.5)*speed/365.25
  g[k,m,int(r['detector'])].append([int(r['season']),float(p['wave']),T,*Y])
 return g
def alt():
 g=refset();W=wisetable();out=[];rr=[]
 C={}
 for (k,m,b),v in g.items():
  z=np.array(v)
  f=fractions(z[:,1]);Y=z[:,3];T=z[:,2];P=f*(R0-T)
  data=np.column_stack([Y,P,Y+P,f,T,Y/f,(Y+P)/f,z[:,4]])
  C[k,m,b]={n:np.median(data[z[:,0]==n],axis=0)for n in [1,2,3] if np.sum(z[:,0]==n)>=3}
 for mw,md in methods:
  j=int(mw=='moment')
  for b,c in [(6,3),(5,3),(6,5),(6,0),(5,0),(3,0)]:
   vals=[]
   for k in common+[ID]:
    left=C.get((k,md,b),{});right=C.get((k,md,c),{}) if c else left
    jointly=sorted(set(left)&set(right))
    if len(jointly)<2:continue
    L=np.array([left[n]for n in jointly]);R=np.array([right[n]for n in jointly])
    if c:
     delta=np.median(L-R,axis=0)
     y,p,z,contrast,_,_,_,cross=delta
     if abs(contrast)<.005:continue
     # The effective displacement uses the actual wavelength and epoch under the frozen R0.
     clock=R0-p/contrast
     l0=y/contrast;l1=z/contrast
    else:
     y,p,z,contrast,clock,l0,l1,cross=np.median(L,axis=0)
    A,D,RW=W[k]
    if abs(clock-RW)<.1:continue
    S=[.6*A[j,0]+.4*(D[j,0]-l0)/(clock-RW),.6*(1+A[j,0])+.4*(D[j,0]+R0-RW-l1)/(clock-RW)]
    vals.append([y,p,z,contrast,clock,l0,l1,cross,*S])
   assert k==ID and len(vals)>1
   target=vals.pop();data=np.array(vals)
   y,p,z,f,clock,l0,l1,cross,S0,S1=target
   hit=np.sum(data[:,9]>.5);fp=np.sum(data[:,8]>.5)
   out.append(dict(mw=mw,md=md,left=b,right=c,n=len(vals),target=y,pred=p,cross=cross,fraction=f,lo=np.quantile(data[:,0],.025),hi=np.quantile(data[:,0],.975),delta_lo=np.quantile(data[:,2],.025),delta_hi=np.quantile(data[:,2],.975),S=S0,hit=hit,fp=fp))
 save('chromatic',out)
def joint():
 W=wisetable();D={**recent(),**recent(True)}
 kp=[r for r in read('mix')if r['band']=='Ks'and float(r['t'])==51529.1946][0]
 fk=float(kp['extra_fraction']);Tk=(float(kp['t'])-57388.5)*speed/365.25
 out=[]
 for mw,md in methods:
  z=[r for r in read('k/stellar')if r['m']==mw and r['b']=='K991217'][0]
  assert abs(float(z['sep'])-(R0-Tk))<1e-6
  K=defaultdict(list)
  for r in read('k/controls'):
   if r['m']==mw and r['b']=='K991217'and float(r['snr'])>=20 and r['source']in common:
    K[r['source'],float(r['frac'])].append(float(r['signed'])*(R0-Tk))
  ids=sorted(k for k in common if (k,0.)in K);j=int(mw=='moment')
  raw=[];sim=[]
  w={r['id']:[float(r['d']),float(r['late'])]for r in read('scores')if r['mw']==mw and r['md']==md and r['interp']=='cubic'and r['profile']=='epsf' and r['case']=='fixed'}
  for k in ids+[ID]:
   A,d,R=W[k];C=D[md,k]
   ks=float(z['u'])if k==ID else np.median(K[k,0.])
   raw.append([d[j,0]+R,C[0]+C[2],ks/fk+Tk])
   if k==ID:continue
   ki=np.interp(fk,[.05,.1],[np.median(K[k,.05]),np.median(K[k,.10])])
   sim.append([w[k][0]+R,w[k][1]+C[2],ki/fk+Tk])
  Q=np.array(raw[:-1]);obj=np.array(raw[-1]);sim=np.array(sim)
  assert np.isfinite(Q).all()and np.isfinite(sim).all()
  scale=np.maximum(.03,1.4826*np.median(abs(Q-np.median(Q,axis=0)),axis=0))
  def fit(Y):
   mu=np.average(Y,weights=scale**-2,axis=-1)
   return mu,np.sum(((Y-mu[...,None])/scale)**2,axis=-1)
  center,cost=fit(obj);s,c=fit(sim)
  out.append(dict(mw=mw,md=md,N=len(ids),m_W=obj[0],m_D=obj[1],m_K=obj[2],scale_W=scale[0],scale_D=scale[1],scale_K=scale[2],center=center,cost=cost,median=np.median(c),worse=np.sum(c>=cost),lo=np.quantile(s,.025),hi=np.quantile(s,.975),K_shift=np.median((sim[:,2]-Q[:,2])*fk),K_ideal=fk*(R0-Tk),K_measured=float(z['u'])))
 save('common_sky',out)
if __name__=='__main__':alt();joint()
