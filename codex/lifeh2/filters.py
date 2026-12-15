from compare import *
def test(d,name):
 x,w,f,c=samples(d);i,j=[np.argmin(abs(x-k))for k in [61069.66197,61070.7492]]
 out=[]
 for factor in [1.2,1.25,1.3]:
  t,r,_=bounds(w,f,factor);eps=np.log(factor)
  for band in ['g','r','SDSS.g','ZTF.g']:
   z=Table.read('pass/'+band+'.xml',format='votable')
   a=np.array(z['Wavelength'])*1.e-4;b=np.array(z['Transmission'])/a
   wt=.5*(np.r_[0,np.diff(a)]+np.r_[np.diff(a),0])*b
   wt/=wt.sum()
   points=[]
   for idx in [i,j]:
    y=np.log(f[idx])-np.log(bb(w[idx],temps[t,None]));k=ext(w[idx])[r]
    assert np.all(ext(a[wt>0]).min(axis=1)>ext(w[idx]).max(axis=1))
    e0=(y[:,1]-y[:,0])/(k[:,0]-k[:,1])
    E=np.maximum(0,e0-2*eps/(k[:,0]-k[:,1])) if idx==i else np.minimum(3,e0+2*eps/(k[:,0]-k[:,1]))
    s=y+k*E[:,None]
    norm=(s+eps).min(1) if idx==i else (s-eps).max(1)
    flux=bb(a[None,:],temps[t,None])*np.exp(norm[:,None]-E[:,None]*ext(a)[r])
    points.append(-2.5*np.log10(flux@wt/3.631e6))
   out.append(dict(method=name,band=band,factor=factor,min_delta=min(points[0]-points[1])))
 return out
if __name__=='__main__':
 d=inputs(True)[ID]
 write('filters.csv',test(d,'aperture')+test(profile(d),'epsf'))
