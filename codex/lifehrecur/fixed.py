from assess import *
active=4
from astropy.io import fits
star=fits.getdata('ckp00_4500.fits',1)
wv=star['WAVELENGTH'].astype(float)/1.e4
fnu=star['g45']*wv**2
fnu*=26.8/np.interp(5000/4500,wv,fnu)
laww,_,law,*_=np.loadtxt('g23.csv',delimiter=',').T
lab=np.load('lab.npz')
temperatures=np.r_[230,600:1601:10,3200,4500,6500,8000]
def planck(w,t):return w**-3/np.expm1(14387.76877503934/w/t)
def profiles(w):
 y=np.interp(w,wv,fnu)
 d=planck(w,temperatures[:,None])/planck(5000/temperatures,temperatures)[:,None]
 A=10**(-.4*.016*3.1*np.interp(w,laww,law))
 return np.vstack([y,d])*A
@lru_cache
def convolve(w,typ):
 K=str(active);tab=lab['center'+K];j=np.argmin(abs(tab[:,1]-w));mid,width=tab[j,1:3]
 x,r=lab[typ+K][j].T
 g=np.argsort(x);g=g[abs(x[g]-mid)<3*width]
 z=x[g]-mid+w;v=np.clip(r[g],0,None)/z
 return np.trapezoid(profiles(z)*v,z,axis=1)/np.trapezoid(v,z)
def flux(a,typ):
 u=np.stack([convolve(w,typ)for w in a[:,0]])
 S=u[:,0:1];cold=9.13803*u[:,1:2];warm=15.53718*u[:,2:-4]
 return np.hstack([S,u[:,-4:],S+cold+warm])
def integrate_matrix(a,y,method,slope,central):
 from stress import weights
 p,v=weights(a,active,method,slope,central)
 return v@np.exp(p@np.log(y))
def tests(F,O,detector=4):
 global active
 active=detector
 convolve.cache_clear()
 if (active,ID)not in O:return
 pts=periods(O[active,ID],active)
 if not pts:return
 stars=[periods(a,active)for (b,s),a in F.items()if b==active and 'bright'in group(s,active)and periods(a,active)]
 out=[]
 for typ in ['Cent','Allpix']:
  cases=[(z[:2],[flux(a,typ)for a in z[:2]]) for z in [pts]+stars]
  for m,t,c in sorted(ratios(pts,active)):
   Q=[]
   for a,y in cases:
    w=[integrate_matrix(zz,ff,m,t,c)for zz,ff in zip(a,y)]
    Q.append(w[0]/w[1])
   Q=np.stack(Q);base=np.median(Q[1:,:5],axis=0)
   assert Q.shape[1]==106
   static=Q[0,45]/base[0]
   out.append(dict(response=typ,method=m,slope=t,central=c,n=len(stars),pure=Q[0,0]/base[0],static=static,minval=Q[0,5:].min()/base.max(),maxval=Q[0,5:].max()/base.min()))
 save('static' if active==4 else 'static'+str(active),out)
def leave(F,O,detector=4):
 global active
 active=detector
 if (active,ID)not in O:return
 pts=periods(O[active,ID],active)
 if not pts:return
 matched=tables(F,active)
 rows=[]
 for h,r in ratios(pts,active).items():
  M=np.stack([x[h]for k,x in matched.items()if 'bright'in group(k,active)])
  for j,z in enumerate(pts[:2]):
   for i in range(len(z)):
    zz=pts.copy();zz[j]=np.delete(z,i,axis=0)
    m,t,c=h
    v=integrate(zz[0],active,m,t,c)/integrate(zz[1],active,m,t,c)/np.median(M,axis=0)
    rows.append(dict(season=j,method=m,slope=t,central=c,frame=int(z[i,4]),w=z[i,0],ap=v[0],ps=v[1],both=int(classify(active,v[None,:])[0]),eligible=int(supports(zz[j],active))))
 save('leave' if active==4 else 'leave'+str(active),rows)
if __name__=='__main__':
 F=source('field');O=source('object')
 for d in [1,2,4]:tests(F,O,d);leave(F,O,d)
