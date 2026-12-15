from measure import *
from scipy.ndimage import median_filter
def angle():
 h=json.loads(Path('headers.json').read_text())
 ra,dec=np.deg2rad(np.array([[304.5137458333,-12.1330552778]]+[[a['header']['src_raj']*15,a['header']['src_dej']]for a in h]).T)
 p=np.c_[np.cos(ra)*np.cos(dec),np.sin(ra)*np.cos(dec),np.sin(dec)]
 a=np.arccos((p[1:]@p[0]))
 hav=np.sin((dec[1:]-dec[0])/2)**2+np.cos(dec[1:])*np.cos(dec[0])*np.sin((ra[1:]-ra[0])/2)**2
 assert np.allclose(a,2*np.arcsin(np.sqrt(hav)))
 print('separations deg',np.rad2deg(a).round(4))
def rank(z,k,tag):
 near=np.r_[0,-np.arange(1,129),np.arange(1,129)]
 v=aperture(z,k,disp=near)
 p=aperture(z,k)
 for i in [np.arange(6),np.arange(6,12),np.arange(12)]:
  a=v[i].sum((0,1));c=a[abs(near)>4]
  sc=(a[0]-np.median(c))/(1.4826022185*np.median(abs(c-np.median(c))))
  s,b,votes,_=summary(p[i])
  print(tag,len(i),i[0],'global',round(float(s),4),b,votes,'local',round(sc,4),sum(c>=a[0]),'best offset',near[a.argmax()])
def swaps(z,k):
 rng=np.random.default_rng(392727)
 for mode in ['time','rows']:
  if mode=='time':
   orders=rng.permuted(np.broadcast_to(np.arange(12),(4096,12)),axis=1)
   paths=k[orders]
  else:
   rolls=rng.integers(1,16,(4096,12,1))
   paths=k[np.arange(12)[None,:,None],(rolls+np.arange(16))%16]
  a=sum(z[np.arange(12)[None,:,None],np.arange(16)[None,None,:],paths+j]for j in [-1,0,1]).sum((1,2))
  obs=aperture(z,k,disp=np.array([0])).sum()
  print(mode,'stronger and equal',sum(a>=obs-1e-8),'fraction overlap',round(np.maximum(0,3-abs(paths-k)).mean()/3,4))
def check(z,t):
 # Independent direct aperture and scalar median calculation with the two specific frequencies
 k=8192+np.rint(((1412484492.2537374-f0)+(t[:,None]+x-836)*(1412484512.1022613-1412484492.2537374)/803)/df).astype(int)
 assert np.array_equal(k,schedules(t)[0])
 for group,expected in [(np.arange(6),4.14928),(np.arange(6,12),3.81470)]:
  v=np.array([np.stack([z[i,j,k[i,j]+d-1]+z[i,j,k[i,j]+d]+z[i,j,k[i,j]+d+1]for j in range(16)]).sum(0) for i in group])
  a=v.sum(0)
  center=np.median(a[1:])
  sc=(a[0]-center)/np.median(abs(a[1:]-center))/1.4826022185
  print('direct check',round(sc,6))
  assert abs(sc-expected)<1e-5
if __name__=='__main__':
 angle()
 t,z,names=load();k=schedules(t)[0]
 check(z,t)
 rank(z,k,'original');swaps(z,k)
 rank(z-np.median(z,axis=(0,1)) ,k,'channel')
 for w in [31,101,301]:
  m=median_filter(z,size=(1,1,w),mode='nearest')
  q=z-m;q/=1.4826022185*np.median(abs(q),axis=-1,keepdims=True)
  rank(q,k,f'median{w}')
