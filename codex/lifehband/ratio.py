from prep import *
def run(error=.10,period=23.60159224,factor=1.25):
 t,d,p,w0,a,f=spectra()
 X=[q for q in read('inputs/summer.csv')if q['detector']=='3']
 t=np.r_[[float(q['t'])for q in zobs()],t,[float(q['mjd'])for q in X]]
 w,l,h,x,r,o=obs()
 l[2:]*=1.25/factor;h[2:]*=factor/1.25
 e=np.linspace(0,.35,3501)
 S,D,k=terms(x,r,555.)
 star=np.zeros((len(t),len(e)))
 for i in range(len(t)):
  sel=r[i]>0
  star[i]=S[i,sel]@np.exp(-e[None,:]*k[i,sel,None])
 ref=read('inputs/thermal.csv')[0]
 pairs=sorted(set([(7,58),(15,58),(15,44),(15,52),(51,58)]+[(i,j) for i in range(len(t))for j in range(len(t))if 2.3<=w[i]<=3.7 and w[j]>4.5]))
 J,K=np.array(pairs).T
 assert (x[J].max(1)<x[K].min(1)).all()
 a=(h[2:,None]/star[2:,1:]).min(0)
 out=[]
 for M in [.6,.7852,1.]:
  if error!=.1 or period!=23.60159224 or factor!=1.25:
   if M!=.7852:continue
  # Conservative upward rounding, relative to the adopted numbers in thermal.csv
  T=np.ceil(1000*float(ref['grain_K'])*(a/A)**.25*(float(ref['M'])/M)**(1/6))/1000
  def values(e0):
   dust=np.zeros((len(t),len(T)))
   for i in np.unique([J,K]):
    sel=r[i]>0
    dust[i]=(r[i,sel]*bb(x[i,sel],T[:,None])*np.exp(-e0[:,None]*k[i,sel])).sum(1)
   return dust
  D0=values(e[:-1]);D1=values(e[1:])
  # Optical data are close to one D6 epoch. Hypothesized low R / low rate
  # imply the cool component contributes <1e-8 mJy in both optical bands
  # at BOTH times independent of any color transform.
  assert T.max()<=555 and max(abs(t[:2]-t[76]))<.51 and np.exp(4*.51)<10
  assert x[:2].max()<x[76].min()
  extra=10*h[76]*(D[:2].sum(1))/(D[76]*np.exp(-k[76]*.35)).sum()
  assert max(extra)<1.e-8
  # log m_g corresponds to a positive exponent on g flux and negative on r.
  # If the star were very faint, the tiny cool signal could not supply the
  # required pseudo-g unless total r is still smaller. But r_star > g_star
  # and r_dust > g_dust at BOTH epochs, so total g itself is >= g instrument low.
  ratio_star=(star[0,:-1]/star[1,1:]).max()
  assert ratio_star<1 and max(x[0])<max(x[1])
  # Direct lower bound for r-star using instrument r is unnecessary.
  # Bound g-star floor at every E via pseudo-g relative to pure star.
  raw=np.array([float(z['raw_zp']) for z in o])
  c0=np.array([float(z['c']) for z in o])
  assert c0[0]<0 and c0[1]>0 and 1-c0[0]>0 and 1+c0[1]>0
  # A cooler than 555 K spectrum obeys g_dust<=r_dust: compare all g to
  # the subset of r redward of the entire g support, dropping blue r weights.
  red=x[1]>x[0].max()
  assert D[0].sum()<(D[1,red]*np.exp(-k[1,red]*.35)).sum()
  gmin=3.631e6*10**(-.4*(raw[0]+error))
  assert gmin>5
  # Both stellar fluxes at both times are > 4.99 mJy. Thus magnitude
  # shifts from the variable components are <1e-7 even after color terms.
  assert 2.5*np.log10(1+max(extra)/4.99)*(1+2*max(abs(c0)))<1.e-7
  unit=-2.5*np.log10(star[:2]/3.631e6)
  # Pseudo g = (1-cg)g + cg*r, pseudo r = (1+cr)r - cr*g.
  coeff=np.array([[1-c0[0],c0[0]],[-c0[1],1+c0[1]]])
  low=np.maximum(coeff,0)@unit[:,:-1]+np.minimum(coeff,0)@unit[:,1:]
  high=np.maximum(coeff,0)@unit[:,1:]+np.minimum(coeff,0)@unit[:,:-1]
  floor=(10**(.4*(low-raw[:,None]-error-1.e-7))).max(0)
  ceiling=(10**(.4*(high-raw[:,None]+error+1.e-7))).min(0)
  eligible=floor<=np.minimum(a,ceiling)
  assert eligible.any() and not eligible.all()
  maximum=np.ones((2,3,len(T)))
  binding=np.zeros((2,3,len(T)),int)
  maximum[:,1:]=0.
  for n,(j,m) in enumerate(pairs):
   # For every stellar amplitude b <= a,
   # R >= max(0, l_j-b*S_j(Elo)) / [Q*(h_m-b*S_m(Ehi))].
   # This is monotone or constant in b, apply both endpoints.
   Q=D0[j]/D1[m]
   assert np.min(h[m]-a*star[m,1:])>1.e-8
   min0=l[j]/(Q*h[m])
   # If stellar flux alone is enough, the requirement is trivially zero.
   # The denominator is positive at both endpoints, asserted above.
   mina=np.maximum(0,l[j]-a*star[j,:-1])/(Q*(h[m]-a*star[m,1:]))
   R=np.maximum(1,np.minimum(min0,mina))
   dt=abs(t[j]-t[m]);P=period
   ph=abs(dt-P*round(dt/P))
   raw=np.stack([R,np.log(R)/max(dt,1.e-12),np.log(R)/max(ph,1.e-12)])
   if dt==0:assert np.all(R<1.e6)
   for mode in ([0,1]if j>1 else [1]):
    binding[mode]=np.where(raw>maximum[mode],n,binding[mode])
    maximum[mode]=np.maximum(maximum[mode],raw)
  for sel,label in enumerate(['IR','joint']):
   for b,measure in enumerate(['ratio','rate','repeat']):
    i=np.where(eligible if sel else True,maximum[sel,b],np.inf).argmin();j,m=pairs[binding[sel,b,i]]
    val=maximum[sel,b,i]
    assert val>=0 and val<[3.,1.,4.][b]
    witness=read('variable.csv')[int(np.where(np.array([.6,.7852,1.])==M)[0][0])]
    slope=next(z for z in read('slopes.csv')if z['label']==witness['label'])
    if M==.6:assert float(witness['M'])>.6
    else:assert float(witness['M'])==M
    cap=[float(witness['factor']),float(slope['slope']),float(slope['periodic'])][b]
    if error!=.1 or period!=23.60159224 or factor!=1.25:cap=""
    else:assert val<=cap+1e-6
    out.append(dict(M=M,mode=label,measure=measure,bound=val,witness=cap,T=T[i],E=e[i],j=j,m=m,dt=abs(t[j]-t[m])))
 return out
if __name__=='__main__':
 save('ratio.csv',run())
 tests=[]
 for err,per,fac in [(.15,23.60159224,1.25),(.2,23.60159224,1.25),(.10,23.60159224,1.3),(.1,23.60159224-.001524,1.25),(.1,23.60159224+.001524,1.25)]:
  tests.extend(dict(error=err,period=f'{per:.8f}',factor=fac,**row) for row in run(err,per,fac)if row['mode']=='joint')
 save('sensitivity.csv',tests)
