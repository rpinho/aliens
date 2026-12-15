from direct16 import *
def diagnostic():
 rows=[];trials=[];ranks=[]
 for a,m,y in dated():
  us=old&event
  visitdays=np.unique(visit[old]);other=visitdays[visitdays!=20161102]
  tag=np.where(visitdays==20161102)[0][0]
  for b in filters:
   k=us&(band==b)
   count=lambda d:np.isfinite(y[(visit==d)&(band==b),0]).sum()
   base=np.nanmedian([np.nanmedian(y[(visit==d)&(band==b),0])for d in other if count(d)>=3])
   expected=center_predict(k,'PDC')[:,24]
   for u in range(4):
    w=np.where(k)[0][u*4:u*4+4]
    rows.append(dict(ap=a,method=m,band=b,block=u,time=np.mean(mid[w])-t0+1035.11,air=np.mean(air[w]),seeing=np.mean(seeing[w]),dx=np.mean(D[w,0,7]),dy=np.mean(D[w,0,8]),fade=np.median(y[w,0])-base,expected=np.median(expected[4*u:4*u+4])))
  for fold in range(2):
   train=other[fold::2];test=other[(1-fold)::2]
   for model0 in ['21','PDC','SAP']:
    med=[];add=[];neg=[];half=[]
    for b in filters:
     def sample(d):return y[(visit==d)&(band==b)]
     z=center_predict(us&(band==b),model0)[:,24]
     c=np.array([np.nanmedian(sample(d),0)for d in visitdays])
     c[np.array([np.isfinite(sample(d)).sum(0)for d in visitdays])<3]=np.nan
     c-=np.nanmedian(c[np.isin(visitdays,train)],0)
     med.append(c)
     def offset(d,alpha):
      q=sample(d)[:,0]
      if np.isfinite(q).sum()<3:return np.nan
      # Same locations in the two or four complete observing groups.
      h=z[np.rint(np.linspace(0,len(z)-1,len(q))).astype(int)]
      return np.nanmedian(q+alpha*h)-np.nanmedian(q)
     add.append([offset(d,1.)for d in visitdays]);neg.append([offset(d,-1.)for d in visitdays]);half.append([offset(d,.5)for d in visitdays])
    joint=np.mean(med,axis=0)
    trainidx=np.isin(visitdays,train);testidx=np.isin(visitdays,test)
    cutoff=max(.0055,np.nanmax(joint[trainidx,0]));obs=joint[tag,0]
    g=joint[testidx,0];h=np.mean(add,0)[testidx];j=np.mean(neg,0)[testidx];l=np.mean(half,0)[testidx]
    ok=np.isfinite(g+h+j+l)
    trials.append(dict(ap=a,method=m,model=model0,fold=fold,n=int(sum(ok)),obs=obs,nominal_added=np.mean(add,0)[tag],threshold=cutoff,false=np.sum(g>cutoff),injected=sum(g+h>cutoff),shallow=sum(g+h<=obs),half=sum(g+l>cutoff),reverse=sum(g+j>cutoff),scatter=mad(g)))
    # Direct eligible controls for depth, not fitted derivative. No amplification from same source.
    sc=joint[tag,matched]
    ranks.append(dict(ap=a,method=m,model=model0,fold=fold,n=np.isfinite(sc).sum(),lower=np.sum(sc<=obs),faded=np.sum(sc>cutoff),shallow=np.sum(sc+np.mean(add,0)[tag]<=obs),mad=mad(sc)))
 write('blocks16.csv',rows);write('splits16.csv',trials);write('ranks16.csv',ranks)
if __name__=='__main__':diagnostic()
