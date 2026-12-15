import numpy as np,csv
from scipy.optimize import brentq
from scipy.stats import spearmanr
def read(k):return list(csv.DictReader(open(k+'.csv')))
def dump(k,rr):
 with open(k+'.csv','w') as o:
  w=csv.DictWriter(o,fieldnames=rr[0].keys(),lineterminator='\n');w.writeheader()
  for r in rr:w.writerow({k:round(v,7) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})
STAR='5628404318169472'
a=read('unwise')
def data(k,b):
 rows=[(float(r['MJDMEAN']),float(r['flux']),int(r['FORWARD'])) for r in a if r['source']==k and int(r['band'])==b]
 return np.array(sorted(rows))
days,_,dirs=data(STAR,1).T
ids=[];curves=[]
for k in [STAR]+sorted(set(r['source'] for r in a)-{STAR}):
 u,v=data(k,1),data(k,2)
 if len(u)!=len(days) or len(v)!=len(days):continue
 if max(abs(u[:,0]-v[:,0]))>3:continue
 if max(abs(u[:,0]-days))>45 or not np.all((u[:,2]==v[:,2])&(u[:,2]==dirs)):continue
 ids.append(k)
 curves.append(22.5-2.5*np.log10(np.array([u[:,1],v[:,1]])))
mags=np.array(curves);median=np.median(mags,axis=2)
changes=mags-median[:,:,None]
def correct(i,mask):
 selected=np.array(mask);selected[i]=False;selected[0]=False
 return mags[i]-np.median(changes[selected],axis=0)
def bb(T): return (4.6/3.4)**3*np.expm1(14387.77/(4.6*T))/np.expm1(14387.77/(3.4*T))
def flux(m):return np.array([309540,171787])[:,None]*10**(-0.4*m)
def slope(f):
 u=np.linalg.svd(f-f.mean(axis=1)[:,None],full_matrices=False)[0][:,0]
 return u[0]/u[1]
def stat(k,label,m):
 w1,w2=m; color=w1-w2; f1,f2=flux(m)
 ratio=slope(flux(m))
 return dict(source=k,selection=label,n=len(w1),w1_range=np.ptp(w1),w2_range=np.ptp(w2),color_range=np.ptp(color),color_std=np.std(color,ddof=1),color_p90=np.quantile(color,.95)-np.quantile(color,.05),red_bright_rho=spearmanr(color,-w2).statistic,red_w1rho=spearmanr(color,-w1).statistic,flux_r=np.corrcoef(f1,f2)[0,1],dF1_dF2=ratio,blackbody_K=brentq(lambda T:bb(T)-ratio,150,10000) if bb(150)<ratio<bb(10000) else np.nan)
allmask=np.ones(len(ids),dtype=bool)
M=correct(0,allmask)
if __name__=="__main__":
 print('paired',len(ids),'photosphere 4500K',bb(4500))
 controls=[stat(k,'full',correct(i,allmask)) for i,k in enumerate(ids)]
 dump('controlcolor',controls)
 for k in ['w1_range','w2_range','color_range','color_std','color_p90']:
  print(k,np.percentile([r[k] for r in controls[1:]],[50,95,100]))
 matched=abs(median[:,1]-median[0,1])<=1
 tests=[controls[0],stat(STAR,'raw',mags[0]),stat(STAR,f'matched_{matched.sum()-1}',correct(0,matched)),stat(STAR,'reactivated',M[:,days>=56600])]
 for v in [0,1]:tests.append(stat(STAR,f'scan{v}',M[:,dirs==v]))
 for label,sel in [('pre2017',days<57772),('since2017',days>=57772)]:tests.append(stat(STAR,label,M[:,sel]))
 for j,d in enumerate(days):tests.append(stat(STAR,'omit_'+str(int(d)),np.delete(M,j,axis=1)))
 dump('colors',tests)
 f1,f2=flux(M);dump('visits',[dict(mjd=d,scan=int(dirs[i]),w1=M[0,i],w2=M[1,i],color=M[0,i]-M[1,i],w1mJy=f1[i],w2mJy=f2[i]) for i,d in enumerate(days)])
