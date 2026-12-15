from pathlib import Path
from astropy.coordinates import EarthLocation,get_body_barycentric
from astropy.time import Time
from astropy.utils import iers
from astropy import units as u
import numpy as np, csv,json,hashlib
iers.conf.auto_download=False
p=Path('../mlc8')
if not p.exists():p=Path('../../../outputs/alien-life/mlc8')
headers=json.loads((p/'headers.json').read_bytes())
pixels=np.load(p/'window.npz')['y']
rows=list(csv.DictReader((p/'peaks.csv').open()))
indices=[i for i,h in enumerate(headers) if h['header']['source_name']=='HIP62207']
assert indices==[6,8,10]
h=[headers[i]['header'] for i in indices]
freq=[];obs=[]
for i,d,r in zip(indices,h,rows):
 y=pixels[i]
 assert hashlib.sha256(y.tobytes()).hexdigest()==headers[i]['sha']
 assert abs(d['src_raj']-h[0]['src_raj'])*15<.000005 and abs(d['src_dej']-h[0]['src_dej'])<.000002
 print('ra dec',d['src_raj']*15,d['src_dej'])
 df=d['foff']*1e6
 assert df<0 and abs(df+2.8355034)<1e-7
 center=round((1724970630-d['fch1']*1e6)/df)
 start=(d['tstart']-57543)*86400
 dt=d['tsamp']
 offsets=np.arange(-30,31)[:,None]*.01*(np.arange(16)-7.5)*dt/df
 z=y.astype(float)
 z-=np.median(z,axis=1,keepdims=True)
 z/=np.median(abs(z),axis=1,keepdims=True)
 bins=np.arange(-512,512)
 kk=np.rint(offsets).astype(int)[:,:,None]+bins+8192
 sums=z[np.arange(16)[None,:,None],kk].sum(1)
 a,b=np.unravel_index(np.argmax(sums),sums.shape)
 f=d['fch1']*1e6+(center+bins[b])*df
 assert abs(f-float(r['hz']))<.00001 and abs((a-30)*.01-float(r['drift']))<1e-8
 freq.append(f)
 obs.append(d['tstart']+dt*8/86400)
 print('start second, midpoint second, frequency Hz, rate Hz/s',round(start), round(start+8*dt,3),round(f,5),(a-30)*.01)
t=Time(obs,format='mjd',scale='utc')
assert np.allclose((t-t[0]).sec,[0,750,1518],rtol=0,atol=1e-4)
ra,dec=np.deg2rad([h[0]['src_raj']*15,h[0]['src_dej']])
target=np.array([np.cos(ra)*np.cos(dec),np.sin(ra)*np.cos(dec),np.sin(dec)])
def unit(x):return x/np.linalg.norm(x,axis=-1,keepdims=True)
def angle(a,b):return np.rad2deg(np.arccos(np.clip(a@b,-1,1)))
def edge(n,b,k):
 # Unit vector maximizing the projection on n given b.dot(ray) >= k.
 q=unit(b)
 g=k/np.linalg.norm(b)
 assert abs(g)<=1
 if b@n>=k:return n
 return g*q+np.sqrt(1-g*g)*unit(n-(n@q)*q)
rng=np.random.default_rng(735116)
vectors=unit(rng.normal(size=(4096,3)))
w=unit(rng.normal(size=(4096,3)))
k=rng.uniform(-.99,.99,4096)
uvec=unit(rng.normal(size=(4096,3)))
ray=np.array([edge(a,b,g) for a,b,g in zip(vectors,w,k)])
dot=lambda x,y:(x*y).sum(axis=1)
assert np.all(dot(w,ray)>=k-1e-10)
onedge=k[:,None]*w+np.sqrt(1-k*k)[:,None]*unit(uvec-dot(uvec,w)[:,None]*w)
assert np.all(dot(vectors,ray)+1e-10>=dot(vectors,onedge))
assert np.allclose(dot(onedge,w),k,atol=1e-10)
assert np.all(dot(-onedge,w)[k>0]<k[k>0])
print('injected boundary, reversed fails, shuffled fails',len(k),sum(dot(-onedge,w)<k),sum(dot(np.roll(onedge,1,0),w)<k))
norm=np.linalg.norm
site=EarthLocation.from_geodetic(-79-50/60-23.4/3600,38+25/60+59.2/3600,806*u.m)
upper=EarthLocation.from_geodetic(site.lon,site.lat,10806*u.m)
c=299792458.
F=freq[0]
dif=np.array(freq)-F
def pos(t):
 return (get_body_barycentric('earth',t).xyz.to_value(u.m)+site.get_gcrs(t).cartesian.xyz.to_value(u.m)).T
def run(time,step,horizon):
 z=unit((upper.get_gcrs(time).cartesian.xyz-site.get_gcrs(time).cartesian.xyz).to_value(u.m).T)
 vel=(pos(time+step*u.s)-pos(time-step*u.s))/(2*step)
 change=F*(vel-vel[0])/c
 def predict(n):return (change@n)/(1+vel[0]@n/c)
 bound=dif[-1]-2*abs(df)
 a=change[-1]-bound*vel[0]/c
 ray=edge(target,a,bound)
 high=edge(z[0],a,bound)
 d=angle(target,ray)
 peak=90-angle(z[0],high)
 hor=np.sin(np.deg2rad(horizon))
 top=edge(unit(change[-1]),z[0],hor)
 limit=(change[-1]@top)/(1-norm(vel[0])/c)
 assert abs(predict(high)[-1]-bound)<1e-6
 assert abs(predict(ray)[-1]-bound)<1e-6
 sampled=unit(rng.normal(size=(65536,3)))
 test=sampled@change[-1]/(1+sampled@vel[0]/c)
 assert test[sampled@z[0]>=hor].max()<=limit
 assert angle(target, sampled[test>=bound].T).min()>=d
 assert (90-angle(z[0], sampled[test>=bound].T)).max()<=peak
 print('target in Hz, full sky upper bound, minimum angle, max first elevation, visible upper bound',predict(target).round(3),*(round(x,4) for x in [norm(change[-1])/(1-norm(vel[0])/c),d,peak,limit]))
 print('closest changes, elevations',predict(ray).round(3),np.rad2deg(np.arcsin(z@ray)).round(3))
 print('highest changes, elevations',predict(high).round(3),np.rad2deg(np.arcsin(z@high)).round(3))
 assert peak< -8 and d>91 and limit<193.1
 if horizon==0:
  # Lower bound from each individual time, and joint feasible minimum.
  lo=dif[1:]-2*abs(df)
  hi=dif[1:]+2*abs(df)
  def allowed(x):
   return np.max(abs(predict(x)-dif))<=2*abs(df)+1e-7
  B=np.r_[change[1:]-lo[:,None]*vel[0]/c,-change[1:]+hi[:,None]*vel[0]/c]
  L=np.r_[lo,-hi]
  for objective in [target,z[0]]:
   candidates=[objective]+[edge(objective,b,k) for b,k in zip(B,L)]
   for i,j in [(0,1),(0,3),(2,1),(2,3)]:
    m=B[[i,j]]
    x=np.linalg.lstsq(m,L[[i,j]],rcond=None)[0]
    if norm(x)>1:continue
    off=np.sqrt(1-norm(x)**2)*unit(np.cross(*m))
    candidates.extend([x+off,x-off])
   result=max((x for x in candidates if allowed(x)),key=lambda x:x@objective)
   assert abs(norm(result)-1)<1e-8
   assert (objective@sampled.T)[np.max(abs((sampled@change.T)/(1+sampled@vel[0]/c)[:,None]-dif),axis=1)<=2*abs(df)].max()<objective@result
   print('joint optimum angle, elevation, changes',round(angle(target,result),4),round(90-angle(z[0],result),4),predict(result).round(4))
  # Explicit witness on the sphere satisfying both changes, allowing two channels.
  ray2=edge(z[0],change[-1]-dif[-1]*vel[0]/c,dif[-1])
  residual=predict(ray2)-dif
  assert abs(residual).max()<2*abs(df)
  assert (z@ray2<0).all()
  print('witness residuals and elevations',residual.round(3),np.rad2deg(np.arcsin(z@ray2)).round(3))
  # Explicit velocity correction with the alternate Astropy treatment.
  from astropy.coordinates import SkyCoord
  for direction in [target,ray2,top]:
   q=SkyCoord(np.arctan2(direction[1],direction[0]),np.arcsin(direction[2]),unit='rad')
   assert np.allclose(q.cartesian.xyz.value,direction)
   v=q.radial_velocity_correction(obstime=time,location=site).to_value(u.m/u.s)
   actual=F*(v-v[0])/(c+v[0])
   print('independent frequency correction',actual.round(3))
   assert abs(actual-predict(direction)).max()<.06
 return predict(target)
nom=run(t,1,0)
for shift in [-144,-18,0,18,144]:run(t+shift*u.s,10,-2)
line=dif[-1]/(t[-1]-t[0]).sec
print('receiver slope and residual, Hz',line,(dif-line*(t-t[0]).sec).round(4))

assert abs(dif[-1]-218.33376)<1e-4 and abs(nom[-1]+172.864)<.05
assert np.max(abs(dif-line*(t-t[0]).sec))<abs(df)
# Deterministic positive and null simulations. Prediction anchored to first scan.
drift=rng.uniform(-.28,.28,4096)
sel=abs(drift)>.005
synthetic=drift[:,None]*(t-t[0]).sec+rng.uniform(-.5,.5,(4096,3))*abs(df)
synthetic-=synthetic[:,:1]
match=lambda trial:np.max(abs(trial-drift[:,None]*(t-t[0]).sec),axis=1)<=2*abs(df)
assert match(synthetic).all() and not match(-synthetic)[sel].any()
print('linear injections, reversed failures above 0.005 Hz/s, shuffled pair matches',match(synthetic).sum(),sel.sum(),match(synthetic[rng.permutation(4096)]).sum())
