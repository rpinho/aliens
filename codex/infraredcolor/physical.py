from color import *
from scipy.stats import rankdata
wv,vf=np.loadtxt("vega.csv",delimiter=",",unpack=True)
def integrate(b,T):
 w,q,_=np.loadtxt('W%d.txt'%b,unpack=True)
 shape=w**(-5)/np.expm1(14387.77/(w*T))
 ref=np.interp(w*10000,wv,vf)
 # wavelength grid is regular. The response is per photon so multiply by wavelength.
 assert np.max(abs(np.diff(w)-.01))<1e-6
 return np.sum(q*w*shape)/np.sum(q*w*ref)
def f(T):return np.array([309540*integrate(1,T),171787*integrate(2,T)])
def ratio(x):return x[0]/x[1]
def response(T):return ratio(f(T))
def temperature(v):return brentq(lambda t:response(t)-v,350,6000)
s=slope(flux(M));tab=[]
for cal in [-.05,0,.05]:
 val=s*10**(-.4*cal)
 tab.append(dict(delta_color=cal,ratio=val,T=temperature(val)))
print('calibrations',tab)
dump("synthetic",tab)
print("stellar ratios",[(t,response(t)) for t in [2500,3500,4500,4700]])
print("spot ratios",[(t,ratio(f(4700)-f(t))) for t in [2000,3000,4000]])
print('grey ratio',np.median(flux(M)[0]/flux(M)[1]))
print("omit visit",np.percentile([temperature(slope(flux(np.delete(M,i,axis=1)))) for i in range(M.shape[1])],[0,50,100]))
for b in ['g','r']:
 for w in [10,30]:
  q=np.array([(float(r['mjd']),-float(r['ztf_mag']),float(r['w2_mJy'])) for r in read('windows') if r["filter"]==b and int(r["days"])==w])
  t,x,y=q.T
  def residual(u,v):return u-v@np.linalg.lstsq(v,u,rcond=None)[0]
  year=np.cos(2*np.pi*(t-58861)/365.25)>0
  v=np.column_stack([np.ones(len(t)),t-t.mean(),year])
  rho=lambda x,y:spearmanr(x,y).statistic
  circ=[rho(np.roll(x,k),y) for k in range(len(x))]
  print(b,w,'rho',round(rho(x,y),3),'season and linear adjustment',round(rho(residual(x,v),residual(y,v)),3),'differences',round(rho(np.diff(x),np.diff(y)),3),'cyclic',sum(abs(z)>=abs(circ[0]) for z in circ),len(x))
