"""Fit independent centroids and compare the target with leave-one-out field residuals."""
import csv, numpy as np
from scipy.optimize import least_squares
def rows(f): return list(csv.DictReader(open(f+'.csv')))
def save(f,rows):
 with open(f+'.csv','w',newline='') as o:
  writer=csv.DictWriter(o,fieldnames=rows[0].keys(),lineterminator='\n')
  writer.writeheader()
  for r in rows:
   writer.writerow({k:(round(v,6) if isinstance(v,(float,np.floating)) else v) for k,v in r.items()})
wise=rows("wise_field")
pix=dict(np.load("pixels.npz"))
gaia=rows("gfield")
data=np.array([[float(r[k] or np.nan) for k in ['ra','dec','pmra','pmdec','ruwe']] for r in gaia])
target="J025411.56+055258.2"
allfits=[]; stats=[]; residuals=[]
def fit(i,b,free,change=None,components=False):
 x0,y0=pix[f'xy{b}'][i]
 trans=pix[f'jac{b}'][i]
 z=pix[f'pix{b}'][i].astype(float)
 window=7 if b==4 else 5
 z=z[9-window:10+window,9-window:10+window]
 y,x=np.mgrid[-window:window+1,-window:window+1]
 if change is not None: z+=change
 z-=np.median(z)
 peak=np.max(z[window-1:window+2,window-1:window+2])
 z/=peak
 sig={1:6.1,3:6.5,4:12}[b]/2.35482/2.75
 def residual(p):
  dx,dy,amp,bg=p[:4]
  s=p[-1] if free else sig
  return (amp*np.exp(-0.5*((x-x0-dx)**2+(y-y0-dy)**2)/s**2)+bg-z).ravel()
 width=lambda v:[v] if free else []
 sol=least_squares(residual,[0,0,1,0]+width(sig),bounds=([-2,-2,0,-5]+width(sig*0.65),[2,2,5,5]+width(sig*1.6)))
 assert sol.success
 if components:
  dx,dy,amp,bg,s=sol.x
  def model(e,n):
   u,v=np.linalg.solve(trans,[e,n])
   return peak*amp*np.exp(-0.5*((x-x0-dx-u)**2+(y-y0-dy-v)**2)/s**2)
  return model
 d=trans@sol.x[:2]
 return d,(sol.x[-1] if free else sig)*2.35482*2.75, max(abs(sol.x[:2]))>1.999
def norm(v): return np.linalg.norm(v,axis=-1)
for b in [3,4]:
 obs=[float(r['t_min']) for r in rows("wise_ob") if float(r['t_max'])-float(r['t_min'])<0.002 and (float(r['em_min'])>1e-5 if b==4 else 7e-6<float(r['em_min'])<1e-5)]
 epoch=2000+(np.mean(obs)-51544.5)/365.25
 print(b,len(obs),epoch, min(obs),max(obs))
 for free in [False,True]:
  objs=[]
  for i,r in enumerate(wise):
   name=r['designation']; s=float(r[f'w{b}snr'] or 0)
   if not (r['cc_flags']=='0000' and r['nb']=='1' and r['ext_flg']=='0' and float(r['w1snr'])>=25 and float(r['w1mpro'])>8 and s>={3:15,4:6}[b] and float(r[f'w{b}mpro'] or 0)>{3:4,4:1}[b]): continue
   ra,dec=map(float,(r['ra'],r['dec']))
   dgaia=(data[:,:2]-[ra,dec])*[3600*np.cos(np.radians(dec)),3600]+data[:,2:4]*(epoch-2016)/1000
   matches=np.where(norm(dgaia)<1)[0]
   found=len(matches)==1 and data[matches[0],4]<1.4
   ga=dgaia[matches[0]] if found else [np.nan,np.nan]
   d,width,boundary=fit(i,b,free)
   w1,w1width,bound1=fit(i,1,free)
   obj=dict(name=name,band=b,width_free=int(free),snr=s,w1minusL=float(r['w1mpro'])-float(r[f'w{b}mpro']),east=d[0],north=d[1],fwhm=width,w1e=w1[0],w1n=w1[1],w1fwhm=w1width,gaia=gaia[matches[0]]['source_id'] if found else '',gae=ga[0],gan=ga[1],edge=int(boundary or bound1))
   allfits.append(obj);objs.append(obj)
  t=next(r for r in objs if r['name']==target)
  for anchor in ['ga','w1']:
   for matched in [False,True]:
    controls=[r for r in objs if r!=t and (anchor=='w1' or r['gaia']) and (not matched or 0.5<=r['snr']/t['snr']<=2)]
    if len(controls)<2: continue
    q=[t]+controls
    raw=np.array([[r['east']-r[anchor+'e'],r['north']-r[anchor+'n']] for r in q])
    corr=np.array([raw[i]-np.median([raw[j] for j in range(1,len(q)) if i!=j],axis=0) for i in range(len(q))])
    radial=norm(corr); control=radial[1:]
    for i,r in enumerate(q):
     residuals.append(dict(band=b,free=int(free),anchor=anchor,matched=int(matched),name=r['name'],east=corr[i,0],north=corr[i,1],radial=radial[i]))
    stats.append(dict(band=b,free=int(free),anchor=anchor,matched=int(matched),N=len(control),east=corr[0,0],north=corr[0,1],distance=radial[0],median=np.median(control),p95=np.quantile(control,0.95,method='inverted_cdf'),max=max(control),larger=sum(control>=radial[0]),edgebound=sum(r['edge'] for r in q)))
save('fits',allfits);save('result',stats);save('residuals',residuals)
