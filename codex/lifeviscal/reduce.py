from obs import *
from probe import peaks
import numpy as np
from scipy.optimize import least_squares
from concurrent.futures import ThreadPoolExecutor
def write(path,rows):
 with open(path+'.csv','w') as f:
  w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n');w.writeheader()
  for row in rows:w.writerow({k:(f'{v:.7f}'if isinstance(v,(np.floating,float))else v)for k,v in row.items()})
def frame(row):
 hd=load(row);h=hd[0].header
 p,q,r=[e.data.astype(float)for e in hd[1:]];g=hd[1].header
 assert h['ESO INS FILT1 NAME']=='B10.7' and h['EXPTIME']==0.0066 and h['ESO DET CHOP CYCSUM'] and h['ESO DET NDIT']==15
 assert g['ESO DET FRAM NDIT']==h['ESO DET NDIT']*h['ESO DET CHOP NCYCLES'] and h['ESO ADA POSANG']==0
 assert all(g[f'CD{i}_{j}']==0 for i in[1,2]for j in [1,2])
 assert np.isfinite(r).all() and r.shape==(512,1024)
 def av(k):return np.mean([h['ESO TEL '+k+' '+x]for x in ['START','END']])
 return dict(file=row['file'],obj=h['ESO OBS TARG NAME'],nod=h['ESO SEQ NODPOS'],throw=h['ESO TEL CHOP THROW'],xoff=h['ESO SEQ CUMOFFSETX'],yoff=h['ESO SEQ CUMOFFSETY'],ndit=g['ESO DET FRAM NDIT'],dit=h['EXPTIME'],am=av('AIRM'),pwv=av('AMBI IWV'),seeing=av('AMBI FWHM'),sky=h['ESO TEL AMBI IRSKY TEMP'],median_adu=np.median(p),int_rms=(r-p+q).std(),int_max=np.abs(r-p+q).max(),end=h['ESO DET FRAM UTC']),r,(p-q)
def position(im,x0,y0):
 p=im[y0-12:y0+13,x0-12:x0+13];y,x=np.mgrid[-12:13,-12:13]
 def res(v):
  a,b,c,s,t,d,e,f,l=v
  return (a*np.exp(-.5*(((x-b)/s)**2+((y-c)/t)**2+2*l*(x-b)*(y-c)/s/t))+d+e*x+f*y-p).ravel()
 v=least_squares(res,[p[12,12],0,0,3,3,0,0,0,0]).x
 a,b,c,s,t,d,e,f,l=v
 sig=1/np.sqrt(np.linalg.eigvalsh([[s**-2,l/s/t],[l/s/t,t**-2]]))
 w=np.maximum((p-np.median(p[(x*x+y*y)>120])),0)*(x*x+y*y<100)
 px=(w*x).sum()/w.sum();py=(w*y).sum()/w.sum()
 return dict(x=x0+b,y=y0+c,moment_delta=np.hypot(px-b,py-c),fwhm_min=2.35482*sig[1],fwhm_max=2.35482*sig[0],peak=a)
def ap(im,x,y,radius=20,estimator=np.median):
 a,b=round(x),round(y);lo,hi=radius+6,radius+16
 p=im[b-hi:b+hi+1,a-hi:a+hi+1]
 v=np.arange(-hi,hi+1);d=(v[:,None]+b-y)**2+(v+a-x)**2
 sky=estimator(p[(d>lo**2)&(d<=hi**2)])
 return (p[d<=radius**2]-sky).sum()
def beams(pair):
 (ha,a,p),(hb,b,q)=pair
 assert ha['nod']+hb['nod']=='AB' and ha['obj']==hb['obj']
 im=a-b
 pts=peaks(im)
 assert abs(pts[3][2])>20*abs(pts[4][2])
 out=[]
 for x,y,sg in pts[:4]:
  sign=int(np.sign(sg));c=position(im*sign,x,y);x,y=c['x'],c['y']
  md=dict(obj=ha['obj'],sign=sign,**c)
  for r in [10,15,20,30,40]:md['adu'+str(r)]=sign*ap(im,x,y,r)
  md['mean20']=sign*ap(im,x,y,20,np.mean)
  md['alt20']=sign*ap(p-q,x,y)
  md['onlyA']=sign*ap(a,x,y)
  md['onlyB']=-sign*ap(b,x,y)
  out.append(md)
 return sorted(out,key=lambda t:(t['x']>410,t['y']))
if __name__=='__main__':
 allrows=manifest()+manifest('manifest')
 with ThreadPoolExecutor(3)as e:frames=list(e.map(frame,allrows))
 write('observations',[f[0] for f in frames])
 mb=[b for i in range(0,6,2)for b in beams(frames[i:i+2])]
 write('beams',mb)
