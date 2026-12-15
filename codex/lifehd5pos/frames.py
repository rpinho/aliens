from core import *
import standard as st,json,sys
from pathlib import Path
data=json.load(open('files.json'));summer={r['file']for r in json.load(open('photometry.json'))}
used={(r['release'],r['obs_id'])for r in json.load(open('odd.json')) if r['d']==5}
new={(r['release'],r['obs_id'])for r in data if r['d']==5}
assert len(new)==len(used)==29 and new.isdisjoint(used)and len(summer)==18
assert len([r for r in data if r['d']==5 and r['file'] not in summer])==11
modes=['epsf','gaussian']
def measured(which):
 z=np.load(which+'.npz')
 keys=z['keys']
 assert list(keys)==([ID] if which=='object'else st.REF)
 ok,B,snr,bg=quality(z['stamps'],z['flags'],z['errors'])
 M=z['meta'][ok];psf=z['psf'];Z=z['stamps'][ok,2:7,2:7].reshape(-1,25).astype(float)-bg[ok,None];B=B[ok]
 k=M[:,5].astype(int);width=M[:,6];frames=M[:,0].astype(int);stars=keys[M[:,1].astype(int)]
 sol={m:fit(Z,B,psf,k,width,m)for m in modes}
 good=np.isfinite(np.array(list(sol.values()))).all((0,2))&(Z.sum(axis=1)>0)
 D=np.full((len(k),2,2),np.nan)
 pos=st.positions(stars);prop=st.speed(stars)*(M[:,7,None]-57388.5)/365.25
 skyerr={m:np.full_like(pos,np.nan)for m in modes}
 for i in np.unique(frames):
  header=fits.Header.fromstring(z['header'][i-31].decode())
  assert abs(header['MJD-AVG']-data[i]['mjd'])<.001 and header['DETECTOR']==5
  w=WCS(header);ix=(frames==i)&good;xy=M[ix,2:4];p=pos[ix]
  fac=np.column_stack([np.cos(np.deg2rad(p[:,1])),np.ones(len(p))])*3600
  D[ix]=np.stack([(w.all_pix2world(xy+d,0)-w.all_pix2world(xy-d,0))*fac/2 for d in ((1,0),(0,1))],axis=-1)
  for m in modes:
   q=w.all_pix2world(xy+sol[m][ix,:2],0)
   skyerr[m][ix]=(q-p)*fac-prop[ix]
 det=np.linalg.det(D[good]);assert np.all((abs(det)>30)&(abs(det)<45))
 refs=defaultdict(dict);rows=[]
 if which=='object':
  for r in read('field_sky'):refs[int(r['frame']),r['mode']][r['source']]=np.array([float(r['east']),float(r['north'])])
 for l in np.flatnonzero(good):
  i=frames[l];star=stars[l]
  for m in modes:
   if which=='field':refs[i,m][star]=skyerr[m][l]
   rows.append(dict(row=l,source=star,mode=m,frame=i,untouched=int(data[i]['file']not in summer),mjd=M[l,7],wave=M[l,4],snr=snr[ok][l],east=skyerr[m][l,0],north=skyerr[m][l,1]))
 selfmask={}
 for r in rows:
  s=r['source'];i=r['frame'];m=r['mode']
  pool=refs[i,m]
  a=np.array([p for key,p in pool.items()if key!=s])
  r['n']=len(a)
  sky=np.array([r['east'],r['north']])
  r['along'],r['across']=(sky-np.median(a,axis=0))@rot if len(a)>=10 else (np.nan,np.nan)
 save(which+'_sky',rows)
 if which=='field':return M,Z,B,k,width,psf,D,stars,sol,rows
def table(rows):
 A=defaultdict(list)
 for r in rows:
  if int(r['n'])>=10:A[r['source'],r['mode']].append(r)
 return A
def coeff(g,split):
 use=np.ones(len(g),bool)if split=='all'else arr(g,'untouched')==1
 q=np.digitize(arr(g,'mjd'),[61000,61200])+1
 if use.sum()<(10 if split=='all'else 4)or np.median(arr(g,'snr')[use])<15:return
 groups=[use&(q==j) for j in [1,2,3]if (use&(q==j)).sum()>=3]if split=='all'else[use]
 if split=='all'and len(groups)<2:return
 T=(arr(g,'mjd')-57388.5)/365.25*speed;F=fractions(arr(g,'wave'))
 assert np.all((F>.30)&(F<.5))
 def score(y):
  valid=np.isfinite(y)&use
  subsets=[v&valid for v in groups if (v&valid).sum()>=(3 if split=='all'else 4)]
  if valid.sum()<(10 if split=='all'else 4)or len(subsets)<(2 if split=='all'else 1):return np.full(6,np.nan)
  v=np.column_stack([y/F/(R0-T),y/F,T,y,F,F*(R0-T)])
  return np.median([np.median(v[z],axis=0)for z in subsets],axis=0)
 return np.flatnonzero(use),np.median(arr(g,'snr')[use]),score
def render(profile):
 M,Z,B,k,width,psf,D,stars,sol,rows=measured('field')
 A=table(rows);S={}
 for (star,m),g in A.items():
  for split in ('unused','all'):
   cf=coeff(g,split)
   if cf is not None:S[star,m,split]=cf
 keys={h[0]for h in S}
 chosen=np.flatnonzero(np.isin(stars,list(keys))&np.isfinite(D[:,0,0]))
 index=np.full(len(k),-1,int);index[chosen]=np.arange(len(chosen))
 Z=Z[chosen];B=B[chosen];k=k[chosen];width=width[chosen];D=D[chosen];M=M[chosen];stars=stars[chosen]
 T=speed*(M[:,7]-57388.5)/365.25;F=fractions(M[:,4])
 tr=sol[profile][chosen]
 def tmpl(uv):
  if profile=='epsf':return template(psf,k,*uv.T)[0]
  return np.exp(-.5*((x-uv[:,0:1])**2+(y-uv[:,1:2])**2)/width[:,None]**2)/(2*np.pi*width[:,None]**2)
 prim=tmpl(tr[:,:2]);results=[]
 for label in ['null']+geom+['reverse']:
  keys=np.where(np.isin(stars,allW),stars,ID)
  sep=positions(label if label!='reverse'else'fixed',keys)
  if label=='random':
   rng=np.random.default_rng(8878)
   outside=sorted(set(stars)-set(allW));phi=dict(zip(outside,rng.uniform(-np.pi,np.pi,len(outside))))
   for i,s in enumerate(stars):
    if s in phi:sep[i]=[R0+.5*np.cos(phi[s]),.5*np.sin(phi[s])]
  sep[:,0]-=T
  if label=='reverse':sep*=-1
  move=np.linalg.solve(D,(sep@rot.T)[...,None])[...,0]
  gain={'gain90':.9,'gain110':1.1,'null':0}.get(label,1.)
  alt=tmpl(tr[:,:2]+move)
  blend=Z+(alt-prim)*tr[:,2:3]*F[:,None]*gain
  for m in modes:
   newfit=fit(blend,B,psf,k,width,m)
   delta=np.einsum('nij,nj->ni',D,newfit[:,:2]-sol[m][chosen,:2])@rot
   if label=='null':assert np.nanmax(abs(delta))<1e-8
   for (star,mo,split),(ix,snr,fn) in S.items():
    if m!=mo:continue
    g=A[star,m];p=index[arr(g,'row').astype(int)];assert min(p)>=0
    val=fn(arr(g,'along')+delta[p,0]);h,c,tau,y0,f,p0=val
    results.append(dict(source=star,split=split,mode=m,profile=profile,case=label,snr=snr,n=len(ix),H=h,C=c,T=tau,Y=y0,F=f,pred=p0))
  print(profile,label,len(results),flush=True)
 save(profile,results)
if __name__=='__main__':
 if sys.argv[1]=='cut':st.cut(Path('../../lifehrecur/raw'),False,False,[5])
 else:render(sys.argv[1])
