from certificate import *
lab=dict(np.load('inputs/lab.npz'))
conv=1.e9*(6.15/206264.806247)**2
def forecast():
 x=json.load(open('inputs/longer.json'));b=json.load(open('inputs/d6.json'))
 prior=[z for z in read('inputs/long_object.csv')if z['detector']=='6' and 4.67<=float(z['wavelength'])<=5 and not 61000<=float(z['mjd'])<=61199]
 known={}
 for z in prior:
  obs=b[int(z['frame'])-len(x)]['obs_id']
  if not any(q['obs_id']==obs and q['d']==3 for q in x):known[obs]=z
 r=read('inputs/centers.csv')
 assert len(known)==9 and len(r)==18 and set(known)==set(q['obs'] for q in r)
 rows=[]
 for kind in ['Cent','Allpix']:
  for trunc in [3,99]:
   for obs,v in known.items():
    a={}
    for z in [q for q in r if q['obs']==obs]:
     k=int(z['d']);center=float(z['um'])
     ci=1 if kind=='Cent' else 3
     t=lab[f'center{k}']
     j=abs(t[:,ci]-center).argmin()
     w,u=lab[f'{kind}{k}'][j].T
     q=abs(w-t[j,ci])<trunc*t[j,ci+1]
     a[k]=response(w[q]-t[j,ci]+center,np.maximum(u[q],0.))
     if k==6:assert abs(center-float(v['wavelength']))<1.e-6
     else:lam=center
    rows.append(dict(obs=obs,kind=kind,trim=trunc,D3_um=lam,star=a[3][0],cool=a[3][1],D3=a[3].sum(),D6=a[6].sum(),ratio=a[6].sum()/a[3].sum(),bare_ratio=a[6][0]/a[3][0],predicted_ap_ratio=float(v['aperture'])*conv/a[3].sum(),predicted_ps_ratio=float(v['epsf'])*conv/a[3].sum()))
 save('forecast.csv',rows)
def factor(x,y):
 assert np.all(x>0) and np.all(y>0)
 return np.maximum(x/y,y/x)
def ap(img):
 return img[...,2:7,2:7].sum(axis=(-2,-1))-25*np.median(img[...,np.maximum(*np.abs(np.indices((9,9))-4))==4],axis=-1)
def checks():
 rng=np.random.default_rng(9702);n=8192
 b=rng.uniform(15,40,n)
 x=b*np.exp(rng.uniform(-np.log(1.2),np.log(1.2),n))
 assert (factor(x,b)<1.25).all()
 y=b*rng.choice([.5,2],n)
 assert (factor(y,b)>1.25).all()
 perm=rng.permutation(x)
 print('random reassignment detections',sum(factor(perm,b)>1.25),n,'weak for neighboring wavelengths')
 dx,dy=rng.uniform(-.75,.75,(2,n,1,1))
 sig=rng.uniform(.45,.70,(n,1,1))
 i,j=np.indices((9,9))-4
 kern=np.exp(-.5*((i-dx)**2+(j-dy)**2)/sig**2)
 kern/=kern.sum((-2,-1),keepdims=True)
 def test(flux):
  noise=rng.normal(0,.04,kern.shape)
  return ap(kern*flux[:,None,None]+noise+rng.uniform(-1,2,(n,1,1)))
 r=factor(test(x),b); print("injected image failures",sum(r>=1.25),r.max()); assert sum(r>=1.25)<82
 assert (factor(test(y),b)>1.25).all()
 # Deliberate uniform sky.
 assert abs(ap(np.ones((9,9))))<1.e-12
if __name__=='__main__':checks();forecast()
