import numpy as np
from pathlib import Path
from scipy.ndimage import shift
bands=['Z','Y','J','H','Ks','J1','J2','J3','J4']
target=np.array([.184,1.250])
ang=2*np.pi*np.arange(36)/36
angles=np.array([target[0]*np.cos(ang)+target[1]*np.sin(ang),target[1]*np.cos(ang)-target[0]*np.sin(ang)]).T
xy=np.stack(np.meshgrid(np.arange(-24,25),np.arange(-24,25)),axis=-1)
def center(image,delta,J):
 if not np.isfinite(image).all():return None
 rd=np.linalg.norm((xy-delta)@np.linalg.inv(J).T,axis=-1)
 bg=image[(rd>=4)&(rd<=6)];base=np.median(bg);rms=1.4826*np.median(abs(bg-base))
 a=image-base
 i,j=np.unravel_index(np.where(rd<=.8,a,-np.inf).argmax(),rd.shape)
 if not (rms>0 and a[i,j]>15*rms):return None
 def refine(x,y,z):
  return np.clip(.5*(x-z)/(x+z-2*y),-.5,.5)if x+z<2*y else 0
 cen=np.array([j-24+refine(*a[i,j-1:j+2]),i-24+refine(*a[i-1:i+2,j])])
 if np.linalg.norm(np.linalg.solve(J,cen-delta))>.8:return None
 return a,cen,a[i,j]/rms
def data(b):
 with np.load('stamps.npz')as rec:
  obs=[]
  for i,(a,p,J)in enumerate(zip(rec[b].astype(float),rec[b+'p'],rec[b+'J'])):
   r=center(a,p,J)
   if r is not None:obs.append((i,*r,J))
 return obs
def contrast(a,c,J,sigma):
 pos=(xy[16:-16,16:-16]-c)@np.linalg.inv(J).T
 weight=lambda d:np.exp(-.5*np.sum(d*d,axis=-1)/sigma**2)
 flux=a[16:-16,16:-16]
 vals=np.sum(weight(pos[None]-angles[:,None,None,:])*flux,(1,2))
 return (vals-np.roll(vals,18))/np.sum(weight(pos)*flux)
def inspect(b):
 obs=data(b)
 if len(obs)<2 or obs[0][0]!=0:print(b,'no valid target, usable',len(obs));return
 for w in [.38,.30,.5]:
  a=np.array([contrast(im,cen,J,w)for i,im,cen,snr,J in obs])
  v=a[0,0];ctrl=a[1:].max(1);angle=10*a[0].argmax()
  count=sum(ctrl>=v);ok=len(ctrl)>=15 and count<=1 and min(angle,360-angle)<=30
  print(b,w,'S/N, N, excess, angle, max control, count, pass',round(obs[0][3],2),len(ctrl),round(v,5),angle,round(max(ctrl),5),count,ok)
if __name__=='__main__':
 for b in bands:
  if b in np.load('stamps.npz'):inspect(b)
