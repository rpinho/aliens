from empirical import *
from epoch import iso
def event():
 z=t+2*1345.648
 u=(part==13)&pdc
 print('Q13 peak depth divided by quarter median',round(1-np.min(a[u&(abs(z)<.4375)])/np.median(a[u]),8))
 print('P5 midpoint finite SAP flags',np.unique(quality[physical&(abs(t+1367.8*2)<.4375+width/2)],return_counts=True))
 for value in [2461419.8,2461421.8,2461421.460]:print(value,iso(value))
def alternate():
 rng=np.random.default_rng(287451)
 # Deterministic overlapping 3-hour centers as a secondary check.
 centers=np.arange(t[0]+.25,t[k][-1]-.25,.125)
 rows=[]
 for label,y,clean in [('pdc',a,False),('sap',s,False),('strict',a,True)]:
  sampled=[model(q) for center in centers if (q:=fit(center,y,clean))]
  parts,d,keep=map(np.asarray,zip(*sampled))
  for name,train in [('odd',parts%2==1),('early',parts<9),('late',parts>=9),('even',parts%2==0)]:
   # Inspect held-out failure when major irregular dips fall in either half.
   cutoff=max(.005,np.quantile(d[train,0,0],.995,method='higher'))
   z=d[~train]
   lo=z[:,:,1:].min(2);hi=z[:,:,1:].max(2)
   reject=(z[:,:,0]>=cutoff)&(lo>=.5*hi)&(lo>0)
   rows.append(dict(mode=label,training=name,N=sum(~train),cutoff=cutoff,fp=np.mean(reject[:,0]),power=np.mean(reject[:,1]),large=np.mean(z[:,0,0]>=.00228)))
 write('partition.csv',rows)
def sorted_phase():
 # Confirm support and quality counterexamples using independent direct +/- cadence containment.
 rows=[]
 for i,(l,r)in enumerate(P,1):
  for p in [l,(l+r)/2,r]:
   valid=(np.abs(t/p-np.rint(t/p))*p<(.4375+width/2))&(np.rint(t/p)!=0)
   hit=valid&physical
   if hit.any():
    uniq,counts=np.unique(quality[hit],return_counts=True)
    qual=' '.join(f'{q}x{n}'for q,n in zip(uniq,counts))
   else:qual=''
   rows.append(dict(w=i,p=p,all=valid.sum(),SAP=hit.sum(),PDC=(valid&pdc).sum(),strict=(valid&strict).sum(),manual=(hit&((quality&256)!=0)).sum(),flags=qual))
 write('flags.csv',rows)
if __name__=='__main__':event();alternate();sorted_phase()
