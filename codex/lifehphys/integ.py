from kernel import *
from scipy.optimize import differential_evolution,minimize
from scipy.sparse import csr_matrix
from witness import prepare
t,d,p,w,a,f=spectra();Y,obs=prepare()
mag=np.array([float(r['raw_zp'])for r in obs])
crit=abs(t-61069.66197)<.002
tab=fits.getdata('inputs/ckp00_4500.fits');aw=tab['WAVELENGTH'].astype(float)*1e-4
af=tab['g45'].astype(float)*aw**2
af=af/np.interp(5000/4500,aw,af)
gx,_,gk,*_=np.loadtxt('inputs/g23.csv',delimiter=',').T
def grid(kind,cut=3):
 x=[];idx=[];v=[]
 def add(j,u,y):
  y=np.array(y)*.5*(np.r_[0,np.diff(u)]+np.r_[np.diff(u),0])
  v.extend(y/y.sum());idx.extend([j]*len(u));x.extend(u)
 for j,(i,mu)in enumerate(zip(d,w)):
  q,r,_,_=profile(int(i),mu,kind,truncate=cut)
  add(j,q,r/q)
 for j,key in enumerate(['g','r']):
  q,r=band(key)
  add(len(w)+j,q,r)
 x=np.array(x);mat=csr_matrix((v,(idx,np.arange(len(x)))))
 assert abs(mat@np.ones(len(x))-1).max()<1e-12
 k=np.interp(x,gx,gk)*(.4*np.log(10)*3.1)
 return x,mat,k
def evaluate(model,geom,include):
 x,mat,k=geom
 atm=np.interp(x,aw,af)
 def predict(u):
  T,D,e,A,C=u
  star=atm if model=='ck' else bb(x,T)/bb(5000/T,T)
  out=mat@((star*A+C*bb(x,D)/bb(5000/D,D))*np.exp(-k*e))
  return out[:-2],ztf(obs,out[-2:])
 def errors(u):
  z,m=predict(u)
  return np.r_[np.log(z[include]/a[include]),np.log(z[include]/f[include]),(m-mag)*np.log(1.25)/.10]
 return predict,errors
def main():
 rows=[]
 for kind in ['Cent','Allpix']:
  geom=grid(kind)
  for test,model in [('original','bb'),('recal','bb'),('recal','ck'),('trial','ck')]:
   include=((t<61050)|(t>61100)) if test=='trial' else (t>0)
   predict,errors=evaluate(model,geom,include)
   if test=='original':
    entry=next(r for r in read('static.csv')if r['test']=='narrow' and r['subset']=='joint')
    u=np.array([float(entry[k])for k in ['T','D','e','A','C']])
   else:
    box=[(4500,4500),(400,1700),(0,.1),(10,70),(0,40)]
    def score(u):return abs(errors(u)).max()
    def cons(h):return h[-1]-abs(errors(h[:-1]))
    res=differential_evolution(score,box,seed=5824,maxiter=70,popsize=6,polish=False,tol=1e-4)
    res2=minimize(lambda h:h[-1],np.r_[res.x,res.fun+1.e-5],method='SLSQP',bounds=box+[(0,2.)],constraints={'type':'ineq','fun':cons},options={'ftol':1.e-10})
    u=res2.x[:-1] if score(res2.x[:-1])<res.fun else res.x
   T,D,e,A,C=u
   z,m=predict(u)
   rat=np.maximum([a/z,f/z],[z/a,z/f])
   zz,_=evaluate(model,grid(kind,99),include)[0](u)
   wide=np.maximum([a/zz,f/zz],[zz/a,zz/f])
   rows.append(dict(model=model,kind=kind,test=test,T=T,D=D,e=e,A=A,C=C,g=m[0],r=m[1],magerr=max(abs(m-mag)),ap=max(rat[0]),ps=max(rat[1]),pair=rat[:,p==1].max(),critical=rat[:,crit].max(),worst=w[rat.max(0).argmax()],wide=wide.max()))
   print(rows[-1])
 save('integ.csv',rows)
if __name__=='__main__':main()
