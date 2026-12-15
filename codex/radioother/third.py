from measure import *
from scipy.ndimage import median_filter
def group():
 y=np.load('window3.npz')['y'].astype(float)
 h=json.loads(Path('headers3.json').read_text())
 raw=np.load('window3.npz')['y']
 assert y.shape==(6,16,16384) and np.all(np.isfinite(y)) and np.all(y>0)
 assert [a['id']for a in h]==list(range(71599,71610,2))
 catalog={u['id']:u for u in json.loads(Path('catalog.json').read_text())['data']}
 for a,p in zip(h,raw):
  assert hashlib.sha256(p.tobytes()).hexdigest()==a['sha']
  hdr=a['header'];url=catalog[a['id']]['url']
  ts=int(re.search('guppi_57529_([0-9]+)_',url)[1])
  assert abs((hdr['tstart']-57529)*86400-ts)<.001
  assert hdr['tsamp']==dt and hdr['foff']*1e6==df and hdr['fch1']==1926.26953125
 t=np.rint([(a['header']['tstart']-57529)*86400-33332 for a in h]).astype(int)
 print('elapsed',t,'targets',[a['header']['source_name']for a in h])
 return t,y,h
def norm(a):
 b=a-np.median(a,-1,keepdims=True)
 return b/(np.median(abs(b),-1,keepdims=True)*1.4826022185)
def checks(z,k):
 rev=aperture(z[:,:,::-1],16383-k,disp=-d)
 assert np.allclose(aperture(z,k),rev,atol=1e-9,rtol=0)
 near=np.r_[0,-np.arange(5,129),np.arange(5,129)]
 for label,data in [('standard',z),('running301',norm(z-median_filter(z,size=(1,1,301),mode='nearest')))]:
  for tag,sh in [('local',near),('full',d)]:
   a=aperture(data,k,disp=sh)
   score,n,v,g=summary(a)
   print(label,tag,'score, shifts as good, total, votes',round(float(score),5),n,len(sh)-1,v)
 for half in [4096,2048]:
  q=norm(z[:,:,8192-half:8192+half])
  assert np.max(abs(k-8192))<512
  sh=d[abs(d)<half-512]
  score,n,v,g=summary(aperture(q,k-8192+half,disp=sh))
  print('half width',half,round(float(score),5),n,len(sh)-1,v)
def reference(z,k):
 ix=8192+int(round((1412500000.-f0)/df))
 print('reference bin offset and frequency Hz',ix-8192,round(f0+df*(ix-8192),4))
 cand=np.flatnonzero(abs(np.arange(z.shape[-1])-ix)>32)
 pos=cand[np.rint(np.linspace(0,len(cand)-1,3010)).astype(int)]
 assert len(np.unique(pos))==3010
 trials=z[:,:,[ix,*pos]].sum(1)
 hits=(trials[:,1:]>=trials[:,:1]).sum(1)
 peak=z[:,:,ix-10:ix+11].sum(1).argmax(-1)-10
 print('reference decoys ≥',hits,'local offsets',peak,'wins all',np.all(hits<=15))
 for name,indices in [('candidate',k-8192),('reference',np.array([ix-8192]))]:
  full=181197313+indices
  print(name,'distance from nearest storage edge',min(np.min(full%1048576),np.min(1048576-1-full%1048576)))
  # 1,033,216 channels per digital band. Use known 1725.5859375 MHz center to define the phase.
  zero=int(round((1725585937.5-1926269531.25)/df))
  local=(full-zero+516608)%1033216
  print(name,'distance from nearest FFT edge',min(np.min(local),np.min(1033216-1-local)))
def run():
 t,y,h=group();z=norm(y)
 sch=schedules(t);k=sch[0];tau=t[:,None]+x
 reverse=8192+np.rint((anchor[2]-(anchor[2]-anchor[1])*(tau-1639)/803)/df).astype(int)
 for label,j in zip(['lastpair','linear','quadratic','published','minus1','plus1','reverse','fixed ratio'],sch+[reverse,np.full_like(k,8192+int(round(anchor[2]/df)))]):
  for w in ([3,1,5]if label=='lastpair' else [3]):score(z,j,w,label)
 checks(z,k)
 reference(z,k)
if __name__=='__main__':run()
