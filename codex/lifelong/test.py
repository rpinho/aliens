from inspectdata import *
from scipy.ndimage import map_coordinates
from scipy.signal import correlate
g=check()
data=np.load('stamps.npz')
offset=data['NIR_Hw']
ra=np.array([float(i['ra'])for i in g]);dec=np.array([float(i['dec'])for i in g])
dist=np.hypot((ra[:,None]-ra)*np.cos(np.deg2rad(dec)),(dec[:,None]-dec))*3600
ids=[i for i,r in enumerate(g) if 14<=float(r['phot_g_mean_mag'])<=19.3 and float(r['ruwe'])<1.4 and sum(dist[i]<5)==1]
assert ids[0]==0
y,x=np.mgrid[-35:36,-35:36]
rad=np.hypot(x,y)
def field(b):
 a=data[b].astype(float)
 c=data[b+'p']
 valid=np.isfinite(a)&(a!=0)
 shifts=[]
 for i in ids[1:]:
  if valid[i][rad<6].all():
   z=a[i].copy()
   z[rad>6]=0
   if z.sum()>0:shifts.append(np.array([(x*z).sum(),(y*z).sum()])/z.sum()+35-c[i])
 delta=np.median(shifts,0);assert np.max(abs(delta))<1.5
 xy=c+delta
 p={}
 for i in ids:
  m=np.stack([y+xy[i,1],x+xy[i,0]])
  mask=map_coordinates(valid[i].astype(float),m,order=1)>.999
  im=map_coordinates(np.where(valid[i],a[i],0.),m,order=1)
  bg=mask&(rad>23)&(rad<33)
  if bg.sum()<100:continue
  im-=np.median(im[bg])
  if (mask&(rad<15)).sum()<70:continue
  p[i]=(im,mask)
 return p,delta
def psf(p,i):
 stars=[]
 for j,(a,m)in p.items():
  if j==0 or j==i or not m[rad<6].all():continue
  stars.append(a/a[rad<6].sum())
 if len(stars)<4:raise ValueError('Too few unaffected PSFs')
 z=np.median(stars,axis=0);z[rad>16]=0
 return z/z.sum()
# Fixed primary amplitude fit and PSF-filtered map of incremental flux
def residual(a,mask,model):
 ann=mask&(rad>=5.5)&(rad<=14.5)
 if ann.sum()<40:return
 A=model[ann];v=a[ann]
 amp=(A@v)/(A@A)
 if amp<=0:return
 q=model.copy();q[rad>6]=0
 u=correlate(mask.astype(float),q*q,mode='same')
 m=correlate((a/amp-model)*mask,q,mode='same')
 return np.where(u>.75*(q*q).sum(),m/u.clip(1e-12),np.nan),u/(q*q).sum(),amp
def stat(p,i,model):
 a,m=p[i]
 result=residual(a,m,model)
 if result is None:return
 flux,coverage,amp=result
 c=offset[0]
 angle=np.arange(36)*np.pi/18
 centers=np.stack([np.cos(angle)*c[0]-np.sin(angle)*c[1],np.cos(angle)*c[1]+np.sin(angle)*c[0]],1)
 maxima=[]
 for cx,cy in centers:
  d=np.hypot(x-cx,y-cy)
  ok=(d<=5)&(rad>5.5)&np.isfinite(flux)
  maxima.append(flux[ok].max() if ok.any()else np.nan)
 def sample(a,v):return a[35+int(round(v[1])),35+int(round(v[0]))]
 loc=np.hypot(x-c[0],y-c[1])<=5
 loc&=(rad>5.5)&np.isfinite(flux)
 if loc.any():
  j,k=np.unravel_index(np.argmax(np.where(loc,flux,-np.inf)),flux.shape)
  pos=[x[j,k],y[j,k]]
 else:pos=[np.nan,np.nan]
 return dict(source=g[i]['source_id'],masked=int(not m[35,35]),amp=amp,cov=sample(coverage,c),fixed=sample(flux,c),diam=sample(flux,c)-sample(flux,-c),peak=maxima[0],maxall=np.nanmax(maxima),east=-.1*pos[0],north=.1*pos[1],W4cov=sample(coverage,offset[1]),W4=sample(flux,offset[1]))
if __name__=='__main__':
 out=[]
 for b in ['NIR_H','NIR_J','NIR_Y','VIS']:
  p,d=field(b)
  t=[]
  for i in p:
   s=stat(p,i,psf(p,i))
   if s:t.append(dict(band=b,**s))
  out.extend(t)
  print(b,'used',len(t),'masked',sum(r['masked']for r in t),'shift',d,'target',t[0])
 write('measure.csv',out)
