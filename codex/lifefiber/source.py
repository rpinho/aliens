"""Two-source fiber models, including a no-ADC stress test."""
from lines import *
from scipy.signal import fftconvolve
from scipy.optimize import nnls
from scipy.linalg import block_diag
from itertools import product
from astropy import units as u
from astropy.time import Time
from astropy.coordinates import EarthLocation,SkyCoord,AltAz
from astropy.utils import iers
iers.conf.auto_download=False
star,neighbor=[r for r in csv.DictReader(open(root/'imaging/sources10.csv'))if r['line']=='8378.4' and r['obj'] in ['3971','3973']]
coord=SkyCoord(float(star['ra'])*u.deg,float(star['dec'])*u.deg)
site=EarthLocation.from_geodetic(-111.599,31.96,2120*u.m)
pos=np.array([float(neighbor[k]) for k in ('east','north')])
def flux(o,c):
 return np.interp(c,[4770.,6231.,7625.,9134.],[float(o['flux_'+k]) for k in 'griz'])
def color(c):
 return flux(star,c)/flux(star,main)*(main/c)**2
def geometry(e):
 h=H[e]
 d=np.array([(h['FIBER_RA']-coord.ra.deg)*np.cos(coord.dec.rad)*3600,(h['FIBER_DEC']-coord.dec.deg)*3600])
 t=Time(h['MJD-OBS']+h['EXPTIME']/172800,format='mjd',scale='utc')
 zenith=SkyCoord(az=0*u.deg,alt=90*u.deg,frame=AltAz(obstime=t,location=site)).icrs
 pa=coord.position_angle(zenith).rad
 proj=np.array([np.sin(pa),np.cos(pa)])
 def alt(c):
  return coord.transform_to(AltAz(obstime=t,location=site,obswl=c*u.AA,temperature=h['OUTTEMP']*u.deg_C,pressure=h['PRESSURE']*u.hPa,relative_humidity=h['HUMIDITY']/100)).alt
 ref=alt(h['LAMBDA_REF'])
 assert abs(1/np.sin(ref.rad)-h['AIRMASS'])<.04
 delta={c:proj*(alt(c)-ref).arcsec for g in old for c in g}
 assert delta[main][1]<0
 return d,delta
geom={e:geometry(e)for e in visits}
@lru_cache(None)
def through(e,c,dx):
 n=int(6/dx)
 x=np.arange(-n,n+1)*dx
 r2=x[:,None]**2+x[None,:]**2
 disk=(r2<.75**2).astype(float)
 fwhm=H[e]['SEEING']*(c/6200)**(-.2)
 beta=3.5
 a2=fwhm**2/(4*(2**(1/beta)-1))
 psf=(1+r2/a2)**(-beta)*(beta-1)/(np.pi*a2)*dx**2
 src=np.exp(-1.678*np.sqrt(r2)/float(neighbor['radius']))
 p=fftconvolve(psf,disk,mode='same')
 b=fftconvolve(p,src/src.sum(),mode='same')
 return x[n:],p[n,n:],b[n,n:]
def response(e,c,kind,resid,offsets,dx):
 d,delta=geom[e]
 sky=d+np.array([0,offsets[visits.index(e)]])-resid*delta[c]
 r,p,b=through(e,c,dx)
 assert np.linalg.norm(sky-pos)<r[-1]-1
 center=np.interp(np.linalg.norm(sky),r,p)
 north=np.interp(np.linalg.norm(sky-pos),r,p if kind=='compact' else b)
 gal=np.interp(np.linalg.norm(sky-pos),r,b)
 cont=center+gal*flux(neighbor,c)/flux(star,c)
 return np.array([center,north])/cont

# Compress local nuisance-projected pixels to amplitudes and retain both components' covariance.
def data():
 rows=[];V=[];ys=[]
 for g in old:
  for e in visits:
   result=fit(e,g,side=True)
   if result is None:continue
   vals,cov,side,_=result
   V.append(cov/side**2)
   ys.extend(vals[:,0]/side)
   rows.extend((e,c)for c in g)
 return rows,np.linalg.inv(np.linalg.cholesky(block_diag(*V))),np.array(ys)
rows,W,y=data()
b=W@y
def design(kind,resid,offsets,free,dx=.025):
 labels=[c for g in old for c in g if free or c!=8297.84]
 A=np.zeros((len(y),len(labels),2))
 for i,(e,c) in enumerate(rows):
  r=response(e,c,kind,resid,offsets,dx)
  if not free and c==8297.84:A[i,0]=r/(2.98*color(c))
  else:A[i,labels.index(c)]=r
 return labels,[W@A[:,:,k] for k in range(2)]
def summary(kind,resid,off,free):
 labels,AB=design(kind,resid,off,free)
 X=np.column_stack(AB)
 a,allcost=nnls(X,b)
 outcomes=[nnls(A,b)[1]**2 for A in AB]
 diffs=[];ratios=[];conds=[];se=[]
 for j,c in enumerate(labels):
  z=np.column_stack([A[:,j]for A in AB])
  cond=np.linalg.cond(z/np.linalg.norm(z,axis=0)) if np.any(z[1:]!=0) else np.inf
  conds.append(cond)
  if j==0:
   primary=np.array([c0==main for e,c0 in rows])
   diffs=[nnls(A[primary,:1],b[primary])[1]**2 for A in AB]
   ratios=[A[1,0]/W[1,1]/(A[0,0]/W[0,0]) for A in AB]
   se=np.sqrt(np.diag(np.linalg.inv(z.T@z))) if cond<1e6 else [np.inf,np.inf]
 return dict(kind=kind,adc=resid,dy1=off[0],dy2=off[1],free=int(free),chi_star=outcomes[0],chi_north=outcomes[1],delta=outcomes[1]-outcomes[0],both=allcost**2,delta_main=diffs[1]-diffs[0],star_ratio=ratios[0],north_ratio=ratios[1],condition_main=conds[0],max_condition=max(conds),star_main=a[0],north_main=a[len(labels)],star_se=se[0],north_se=se[1])
def predict(A,B):
 # Signed residualized scores with exact NNLS projections on each independent block.
 Q=A.T@A
 ratio=A.T@B
 assert np.count_nonzero(abs(Q)>1e-8)==len(Q)+2
 coeff=np.linalg.solve(Q,ratio)
 h=(ratio**2/Q.diagonal()[:,None]).clip(0)
 h[ratio<0]=0
 pair=np.array([1,2])
 assert abs(Q[1,2])>1e-8
 h12=(coeff[pair]*ratio[pair]).sum(0)
 ok=(coeff[pair]>=0).all(0)
 h[1]=np.where(ok,h12,h[pair].max(0));h[2]=0
 return (B*B).sum(0)-h.sum(0)
def simulate(kind,resid,off,N=4096):
 rng=np.random.default_rng(20261213)
 labels,AB=design(kind,resid,off,False)
 noise=rng.standard_normal((len(y),N))
 perm=rng.integers(0,2,size=(5,N))
 out=[]
 for tag,A,sign in zip(['star','north'],AB,[1,-1]):
  flux=nnls(A,b)[0]
  base=np.linalg.solve(W,A@flux)
  for scale in (1,10):
   for swapped in [False,True]:
    truth=np.repeat((scale*base)[:,None],N,axis=1)
    if swapped:
     # Exchange noiseless visit means per family before sampling each visit's noise.
     pairs=[(0,1),(3,5),(4,6),(7,8),(9,10),(11,12)]
     group=[next(i for i,g in enumerate([old[0]]+old[2:]) if rows[j][1] in g) for j,k in pairs]
     assert group==[0,1,1,2,3,4] and all(rows[j][1]==rows[k][1] for j,k in pairs)
     for i,(j,k) in enumerate(pairs):
      use=perm[group[i]].astype(bool)
      truth[j,use],truth[k,use]=truth[k,use],truth[j,use]
     # No counterpart for the single weak [O III] measurement. Keep it as observed.
    Y=W@truth+noise
    chi=[predict(M,Y) for M in AB]
    for c,M in zip(chi,AB):
     assert max(abs(c[k]-nnls(M,Y[:,k])[1]**2) for k in range(15))<1e-7
    delta=(chi[1]-chi[0])*sign
    out.append(dict(kind=kind,adc=resid,dy1=off[0],dy2=off[1],source=tag,scale=scale,swapped=int(swapped),N=N,correct=int(sum(delta>0)),correct9=int(sum(delta>=9)),incorrect9=int(sum(delta<=-9)),median=np.median(delta)))
 return out
if __name__=='__main__':
 assert len(rows)==13 and np.isclose(rows[1][1],main)
 write('geometry.csv',[dict(e=e,c=c,east=d[0],north=d[1],free_e=dd[0],free_n=dd[1])for e,(d,delta) in geom.items()for c,dd in delta.items()])
 out=[];res=[]
 for kind in ['compact','extended']:
  for r in [0,-.1,.1,-.25,.25,1.]:
   for off in product([0.,-.05,.05],repeat=2):
    for free in [False,True]:
     ans=summary(kind,r,off,free)
     out.append(ans)
    if (r==0 and off in [(0,0),(-.05,.05),(.05,-.05)]) or (r==1 and off==(0,0)):
     res.extend(simulate(kind,r,off))
  for dx in [.025,.0125]:
   a=[response(e,main,kind,0,(0,0),dx) for e in visits]
   ratio=a[1]/a[0]
   if dx==.025:coarse=ratio
   else:assert max(abs(ratio-coarse))<.003
 write('sources.csv',out);write('simulation.csv',res)
