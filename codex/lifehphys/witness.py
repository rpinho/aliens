from shared import *
B=['Ks','W1','W2','W3','W4']
def prepare():
 ks=read('catalogs/fp_psc.csv')[0]
 w=read('catalogs/allwise_p3as_psd.csv')[0]
 assert ks['designation']=='02541155+0552593' and w['designation']=='J025411.56+055258.2'
 mag=np.array([float(ks['k_m'])]+[float(w[f'w{i}mpro'])for i in range(1,5)])
 F0=np.array([vega(k) for k in B]);Y=F0*10**(-.4*mag)
 obs=[r for r in read('inputs/measure.csv') if r['method']=='psf']
 return Y,obs
def report():
 Y,obs=prepare()
 s=spectra()
 t,d,p,w,a,f=s
 print('N',len(w),'data',Y)
 print('span',np.c_[d,w,a,f][:3])
 mag=np.array([float(r['raw_zp'])for r in obs])
 assert abs(ztf(obs,ztf_inverse(obs))-mag).max()<1e-10
 rows=[];path=[]
 for name,T,e in [('base',4500,0),('low',4400,0),('high',4600,0),('gaia',4510,.03),('red',4500,.1),('hot',4800,.1)]:
  S=seds([T,800,250],e)
  K=np.array([integrate(k,S)for k in B]);P=np.array([integrate(k,S)for k in ['g','r']])
  for subset in [[0,2,4],[1,2,4],[1,3,4]]:
   x=solve(K[subset],Y[subset])
   if x.min()<0:continue
   resid=-2.5*np.log10(K@x/Y)
   z=ztf(obs,P@x)-mag
   pred=x@S(w)
   ratios=np.maximum([a/pred,f/pred],[pred/a,pred/f])
   crit=abs(t-61069.66197)<.002
   assert crit.sum()==6
   out=dict(test=name,anchors=''.join(str(i) for i in subset),T=T,e=e,star=x[0],warm=x[1],cold=x[2],g=z[0],r=z[1],**dict(zip(B,resid)))
   for m,j in zip(['ap','ps'],ratios):
    out.update({m+'all':max(j),m+'pair':max(j[p==1]),m+'crit':max(j[crit]),m+'worst':w[j.argmax()],m+'fail':sum(j>1.25)})
   rows.append(out)
   if name=='base' and subset[0]==0:
    for i in range(len(w)):
     path.append(dict(mjd=t[i],d=int(d[i]),paired=int(p[i]),w=w[i],aperture=a[i],epsf=f[i],model=pred[i],ap_ratio=a[i]/pred[i],ps_ratio=f[i]/pred[i]))
 save('transport.csv',rows);save('prediction.csv',path)
if __name__=='__main__':report()
