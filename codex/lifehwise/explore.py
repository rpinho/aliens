from solver import *
from dataclasses import dataclass
warm,cool=np.meshgrid(np.arange(600,1601,10),np.arange(100,501,10))
warm,cool=warm.ravel(),cool.ravel()
iw=np.array([temp_index(t)for t in warm]);ic=np.array([temp_index(t)for t in cool])
@lru_cache
def measurements(mode):
 z,zp=filters()
 # Zeros of magnitude systems retained separately.
 A=np.array([z['W'+str(i)]for i in range(1,5)])
 zero=np.array([zp['W'+str(i)]for i in range(1,5)])
 c=read('allsky_4band_p1bs_psd.csv')
 groups=[[q for q in c if (float(q['mjd'])<55300)==b]for b in (True,False)]
 assert list(map(len,groups))==[14,5]
 cryo=np.array([np.median([[float(x[f'w{i}mpro'])for i in range(1,5)]for x in g],axis=0)for g in groups])
 if mode=='allwise':
  c=read('allwise_p3as_psd.csv')[0]
  cryo=np.array([[float(c[f'w{i}mpro'])for i in range(1,5)]])
 if mode=='clean':
  cryo=np.array([np.median([[float(x[f'w{i}mpro'])for i in range(1,5)]for x in g if x['cc_flags']=='0000'],axis=0)for g in groups])
 u=np.array([[float(r['w1']),float(r['w2'])]for r in read('visits.csv')])
 n=np.array([[float(r['W1']),float(r['W2'])]for r in read('neowise.csv')])
 n=-2.5*np.log10(n/[309.54,171.787])
 mag=n if mode=='neo'else u if mode=='unwise'else np.vstack([u,n])
 return z,zp,A,zero,mag,cryo

def blocks(mode,star,tol,off=0.):
 z,zp,A,zero,mag,cryo=measurements(mode)
 for name,curves,Z,measure,t in [('visits',A[:2],zero[:2],mag+np.array([off,0]),[tol,tol]),('cryo',A,zero,cryo+[off,0,0,0],[tol,tol,.10,.20]),('ks',z['Ks'][None,:],np.array([zp['Ks']]),np.array([[float(read('fp_psc.csv')[0]['k_m'])]]),[.10])]:
  y=Z*10**(-.4*measure);delta=10**(.4*np.array(t))
  yield name,curves,y/delta-star*curves[:,0],y*delta-star*curves[:,0]
def modern(star,fac):
 A,obs=infrared()
 return 'modern',A,obs.max(0)[None,:]/fac-star*A[:,0],obs.min(0)[None,:]*fac-star*A[:,0]
def combine(blocks):
 lo=np.zeros(len(iw));hi=np.full_like(lo,np.inf)
 for key,A,x,y in blocks:
  l,h=select(A[:,iw].T,A[:,ic].T,x,y)
  lo=np.maximum(lo,l);hi=np.minimum(hi,h)
 return lo,hi
def matched(lo,hi):return np.where(lo<=hi+1.e-10)[0]
def addmod(lo,hi,star,fac):
 ix=matched(lo,hi)
 outl=lo.copy();outh=hi.copy()
 name,A,x,y=modern(star,fac)
 if len(ix):
  l,h=select(A[:,iw[ix]].T,A[:,ic[ix]].T,x,y)
  outl[ix]=np.maximum(outl[ix],l);outh[ix]=np.minimum(outh[ix],h)
 return outl,outh
def span(m):
 return (int(np.min(m)),int(np.max(m)))if len(m)else ('','')
def run(mode,star,tol,off):
 allblocks=list(blocks(mode,star,tol,off))
 l,h=combine(allblocks[:1]);l2,h2=combine(allblocks[1:2])
 lo,hi=combine(allblocks)
 out=[];cases=[]
 for fac in [1.25,1.15]:
  a,b=addmod(lo,hi,star,fac)
  good=matched(a,b);tt=warm[good];kk=cool[good]
  t0,t1=span(tt);c0,c1=span(kk)
  row=dict(mode=mode,star=star,tol=tol,off=off,fac=fac,pairs=len(matched(l,h)),four=len(matched(l2,h2)),history=len(matched(lo,hi)),no_cold=np.sum((lo<=0)&(hi>=0)),plus_ir=len(good),t0=t0,t1=t1,c0=c0,c1=c1,nominal=np.sum(tt==1150))
  out.append(row)
  for i in good:cases.append(dict(mode=mode,star=star,tol=tol,off=off,fac=fac,tw=warm[i],tc=cool[i],lo=a[i],hi=b[i]))
 return out,cases
if __name__=='__main__':
 rows=[];cases=[]
 for mode,s,off in [(m,1.,0.)for m in ['both','neo','unwise','allwise','clean']]+[('both',s,0.)for s in [.95,1.05]]+[('both',1.,off)for off in [-.05,.05]]:
  for tol in [.05,.10]:
   q,w=run(mode,s,tol,off);rows+=q;cases+=w
   print(q[0],flush=True)
 write('diagnostics.csv',rows)
 if cases:write('feasible.csv',cases)
