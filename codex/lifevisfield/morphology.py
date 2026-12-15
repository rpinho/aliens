from verify import *
from scipy.optimize import least_squares
from scipy.stats import spearmanr
def fit(img,px,py,sgn):
 y,x=np.mgrid[-14:15,-14:15];u=img[y+py,x+px]*sgn;ap=(x*x+y*y)<=14**2
 def cost(v):
  dx,dy,logw,logh,ang,amp,c,a,b=v
  wx=np.exp(logw);wy=np.exp(logh)
  xx=((x-dx)*np.cos(ang)-(y-dy)*np.sin(ang))/wx
  yy=((x-dx)*np.sin(ang)+(y-dy)*np.cos(ang))/wy
  return (amp*np.exp(-.5*(xx**2+yy**2))+c+a*x+b*y-u)[ap]
 opt=least_squares(cost,[0,0,np.log(4),np.log(4.5),0,.6,0,0,0],bounds=([-8,-8,0,0,-6,0,-2,-1,-1],[8,8,2.5,2.5,6,2,2,1,1]))
 x0,y0,w,h,ang,amp=opt.x[:6]
 return np.array([px+x0,py+y0,*sorted([np.exp(w)*2.355,np.exp(h)*2.355]),amp,np.std(opt.fun)])
def assess():
 f=np.load('f.cache.npy');m=np.load('m.cache.npy')
 p=norm('frozen.json')['peaks'];x,y=p[0]['x'],p[0]['y']
 def group(img):
  return np.stack([fit(img,x+dx,y+dy,s)for (dx,dy),s in zip(offset,sign)])
 arr=group(f.mean(0));print('beam Gaussian center x y, fwhm pixels, peak, local residual RMS');print(np.round(arr,4))
 xy=arr[:,:2];print('effective vectors',np.round([np.mean(xy[2:]-xy[:2],0),np.mean(xy[1::2]-xy[::2],0)],4))
 print('odd/even/early/late fit centers and mean FWHM axes')
 for imgs in [f[::2],f[1::2],f[:7],f[7:]]:
  print(np.round(group(imgs.mean(0)).mean(0)[:4],4))
 print('relative discovery offsets dx,dy and nominal separations arcsec')
 for v in p[1:]:
  a,b=v['x']-x,v['y']-y
  print(a,b,round(.0453*np.hypot(a,b),4))
 def getsc(im):return fluxpos(maps(im).mean(0),p)
 mean=f.mean(0);med=np.median(f,axis=0)
 print('median frame flux',np.round(getsc(med),4))
 print('row/col med correction',np.round(getsc(mean-np.median(mean,axis=0)-np.median(mean,axis=1)[:,None]),4))
 # independent direct dot on raw pixels without FFT
 a=np.array([np.mean([np.sum(z[y+dy-20:y+dy+21,x+dx-20:x+dx+21]*g)*s for (dx,dy),s in zip(offset,sign)])for z in f]);np.testing.assert_allclose(a,m[:,y-y0,x-x0],atol=1e-6)
 print('leave one out range',np.round(np.percentile((a.sum()-a)/13,[0,100]),4))
 # rank associations only descriptive, temporally correlated
 sig=[];ap=[]
 for k,img in enumerate(f):
  r=manifest('manifest')[4*k:4*k+4]
  sig.append(np.mean([load(i)[0].header['ESO TEL AMBI FWHM START']for i in r]))
  ap.append(np.mean([s*aperture(img,x+dx,y+dy)for (dx,dy),s in zip(offset,sign)]))
 print('event rho matched vs optical seeing and time',round(spearmanr(a,sig).statistic,4),round(spearmanr(a,np.arange(14)).statistic,4))
 print('per-event aperture early/late means',np.round([np.mean(ap[:7]),np.mean(ap[7:])],4))
 print('primary Fourier/direct agreement, mean',round(a.mean(),5))
 print('local sign order, raw fixed score')
 for (dx,dy),s in zip(offset,sign):
  z=np.array([np.sum(j[y+dy-20:y+dy+21,x+dx-20:x+dx+21]*g)*s for j in f])
  print((z>0).sum(),round(z.mean(),4),round(z.std(ddof=1),4))
if __name__=='__main__':assess()
