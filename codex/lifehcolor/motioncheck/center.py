from base import *
Y,X=np.mgrid[-5:6,-5:6];R=X*X+Y*Y
sample=R<=16
x=X[sample];y=Y[sample]
def coords(patches):
 im=patches.astype(float)
 ring=im[:,R>=20]
 mask=np.isfinite(im[:,sample])
 ok=(mask.sum(1)>=39)&np.isfinite(im[:,4:7,4:7]).all((1,2))&(np.isfinite(ring).sum(1)>=20)
 ix=np.flatnonzero(ok)
 sky=np.nanmedian(ring[ix],axis=1)
 noise=np.nanmedian(abs(ring[ix]-sky[:,None]),axis=1)*1.4826
 peak=im[ix][:,R<=2].max(1)-sky
 snr=peak/np.maximum(noise,1.e-7)
 select=(noise>0)&(snr>=15);ix=ix[select]
 snr=snr[select];peak=peak[select];sky=sky[select]
 z=(im[ix][:,sample]-sky[:,None])/peak[:,None]
 valid=mask[ix];z[~valid]=0
 q=np.zeros(len(z));u=q.copy()
 for _ in range(20):
  w=z*np.exp(-((x-q[:,None])**2+(y-u[:,None])**2)/(2*1.15**2))
  den=np.maximum(w.sum(1),1.e-7)
  q=np.clip((w@x)/den,-3,3);u=np.clip((w@y)/den,-3,3)
 mom=np.column_stack([q,u])
 par=np.tile([1.,0.,0.,1.,0.],(len(z),1))
 for _ in range(12):
  a,q,u,s,c=par.T[:,:,None]
  dx=x-q;dy=y-u;r2=dx*dx+dy*dy;v=np.exp(-.5*r2/(s*s));f=a*v;h=f/(s*s)
  J=np.stack([v,h*dx,h*dy,h*r2/s,np.ones_like(v)],-1)*valid[...,None];jt=J.swapaxes(1,2)
  dp=np.linalg.solve(jt@J+np.eye(5)*1.e-9,jt@(z-f-c)[...,None])[...,0]
  par+=np.clip(dp,-.55,.55);par[:,3]=np.clip(par[:,3],.35,2.5)
 gauss=par[:,1:3]
 good=(np.linalg.norm(gauss,axis=1)<=1.5)&(np.linalg.norm(mom,axis=1)<=1.5)&(par[:,3]>=.65)&(par[:,3]<=1.55)&(par[:,0]>0)
 return ix[good],np.stack([gauss,mom],axis=1)[good],np.column_stack([snr,sky,peak,par])[good]
def reduce(b,obj=False,chunk=2500):
 f=tag(b,obj);z=np.load(f+'.npz');keys=z['ids']
 assert list(keys)==([ID]if obj else REF)
 pix=z['pix'];im=z['im'];values=[]
 for lo in range(0,len(im),chunk):
  row,c,params=coords(im[lo:lo+chunk]);row+=lo
  d=pix[row]
  mat=d[:,7:].reshape(-1,2,2)
  assert np.all((np.abs(np.linalg.det(mat))**-.5>2500)&(np.abs(np.linalg.det(mat))**-.5<3000))
  resid=np.linalg.solve(mat,(c-d[:,None,5:7]).swapaxes(1,2)).swapaxes(1,2)
  for j,idx in enumerate(row):
   i,e,k=d[j,:3].astype(int)
   values.append(dict(source=keys[k],row=idx,frame=i,visit=e,ga_e=resid[j,0,0],ga_n=resid[j,0,1],mo_e=resid[j,1,0],mo_n=resid[j,1,1],snr=params[j,0],sky=params[j,1],amp=params[j,2],a=params[j,3],x=params[j,4],y=params[j,5],sigma=params[j,6],base=params[j,7]))
 save(f,values)
def block(rows):
 return np.array([[float(r[k])for k in ['ga_e','ga_n','mo_e','mo_n']]for r in rows]).reshape(-1,2,2)
def corrected(b,obj=False):
 field=defaultdict(list);objects=defaultdict(list)
 for r in read(tag(b)):field[int(r['frame'])].append(r)
 if obj:
  for r in read(tag(b,True)):objects[int(r['frame'])].append(r)
 frames_out=[]
 for i,other in sorted(field.items()):
  loc=block(other)
  if len(loc)<10+int(not obj):continue
  pts=objects[i]if obj else other
  if not pts:continue
  cent=block(pts)
  for j,r in enumerate(pts):
   ref=loc if obj else np.delete(loc,j,axis=0)
   Q=(cent[j]-np.median(ref,axis=0))@rot
   frames_out.append(dict(source=r['source'],frame=i,visit=int(r['visit']),row=int(r['row']),nref=len(ref),snr=float(r['snr']),ga_u=Q[0,0],ga_v=Q[0,1],mo_u=Q[1,0],mo_v=Q[1,1]))
 save('adjusted_'+tag(b,obj),frames_out)
 return frames_out
def collapse(pts):
 visits=defaultdict(list);quality=defaultdict(list)
 for r in pts:
  s=r['source'];e=int(r['visit']);quality[s].append(float(r['snr']))
  visits[s,e].append([float(r[k])for k in ('ga_u','ga_v','mo_u','mo_v')])
 per=defaultdict(dict);out=[]
 for (s,e),v in visits.items():
  if len(v)<2:continue
  per[s][e]=np.median(v,axis=0).reshape(2,2)
 for s,h in sorted(per.items()):
  e=np.array(sorted(h));y=np.stack([h[i]for i in e])
  if len(e)<12 or np.ptp(t[e])<8 or high[e].sum()<3 or (~high[e]).sum()<3 or not t[e].min()<-4 or t[e].max()<6:continue
  snr=np.median(quality[s])
  if snr<30:continue
  out.append((s,e,y,snr))
 return out
def months(b,obj=False):
 stats=collapse(corrected(b,obj));rows=[]
 for s,e,y,snr in stats:
  for j,q in zip(e,y):rows.append(dict(source=s,visit=j,t=t[j],snr=snr,ga_u=q[0,0],ga_v=q[0,1],mo_u=q[1,0],mo_v=q[1,1]))
 save('months_'+tag(b,obj),rows)
 return stats
