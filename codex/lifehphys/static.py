from witness import *
from scipy.optimize import differential_evolution,minimize
def run():
 t,d,p,w,a,f=spectra()
 Y,obs=prepare()
 optical=np.array([float(r['raw_zp'])for r in obs])
 crit=abs(t-61069.66197)<.002
 assert crit.sum()==6
 wave=np.r_[w,band('g')[0],band('r')[0]]
 x,_,k,*_=np.loadtxt('inputs/g23.csv',delimiter=',').T
 ek=np.interp(wave,x,k)*.4*np.log(10)*3.1
 W=[]
 for j,key in enumerate(['g','r']):
  u,r=band(key);v=r*.5*(np.r_[0,np.diff(u)]+np.r_[np.diff(u),0])
  W.append(np.pad(v,(0,len(band('r')[0])) if j==0 else (len(band('g')[0]),0)))
 W=np.array(W)
 def fast(theta):
  T,D,e,A,B=theta
  raw=A*bb(wave,T)/bb(5000/T,T)+B*bb(wave,D)/bb(5000/D,D)
  z=raw*np.exp(-ek*e)
  return z[:len(w)],ztf(obs,W@z[len(w):])
 rows=[];witness=[]
 for label,box in [('fixed',[(4500,4500),(800,800),(0,.25),(10,70),(0,40)]),('narrow',[(4400,4600),(400,1650),(0,.10),(10,70),(0,40)]),('free',[(2700,6000),(400,1650),(0,.55),(10,70),(0,40)])]:
  for data,idx in [('joint',p>=0),('pair',p==1),('trial',(t<61050)|(t>61100))]:
   def errors(theta):
    z,m=fast(theta)
    return np.r_[np.log(z[idx]/a[idx]),np.log(z[idx]/f[idx]),(m-optical)*np.log(1.25)/.10]
   def score(theta):return np.max(np.abs(errors(theta)))
   res=differential_evolution(score,box,seed=76543,maxiter=160,popsize=7,polish=False,tol=1e-5)
   def cons(u):return u[-1]-abs(errors(u[:-1]))
   res2=minimize(lambda u:u[-1],np.r_[res.x,res.fun+.0001],method='SLSQP',bounds=box+[(0,2.)],constraints={'type':'ineq','fun':cons},options={'ftol':1.e-11})
   theta=res2.x[:-1] if score(res2.x[:-1])<res.fun else res.x
   T,D,e,A,C=theta
   z,m=fast(theta)
   slow=seds([T,D],e)
   q=np.array([A,C])
   assert abs(q@slow(w)/z-1).max()<1e-10
   assert abs(ztf(obs,np.array([integrate(k,slow) @ q for k in ['g','r']]))-m).max()<1e-10
   hg=-2.5*np.log10(np.array([integrate(k,slow)@q for k in B])/Y)
   rat=np.maximum([a/z,f/z],[z/a,z/f])
   out=dict(test=label,subset=data,T=T,D=D,e=e,A=A,C=C,g=m[0],r=m[1],maxmag=max(abs(m-optical)),ap=rat[0].max(),ps=rat[1].max(),pair=rat[:,p==1].max(),critical=rat[:,crit].max(),worst=w[rat.max(0).argmax()],**dict(zip(B,hg)))
   rows.append(out)
   print(label,data,T,D,e,out['maxmag'],out['ap'],out['ps'],out['critical'])
   for i in range(len(w)):
    witness.append(dict(test=label,subset=data,mjd=t[i],d=int(d[i]),paired=int(p[i]),w=w[i],aperture=a[i],epsf=f[i],model=z[i],ap_ratio=a[i]/z[i],ps_ratio=f[i]/z[i]))
 save('static.csv',rows);save('witness.csv',witness)
if __name__=='__main__':run()
