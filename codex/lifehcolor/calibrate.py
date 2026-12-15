from prep import *
from motion import get
conv=np.log(10)/2.5
def source(b):
 s,d,e=get()
 keys={r['id']:r for r in read('merged')}
 control=[];ids=[];target=None
 t=d[STAR,b][:,0]
 for k in e:
  if k not in keys:continue
  x=d[k,b]
  if len(x)!=len(t)or np.max(abs(x[:,0]-t))>.1:continue
  a=(float(keys[k]['W'+str(b)])-x[:,4])*conv
  if k==STAR:target=a
  else:control.append(a);ids.append(k)
 assert target is not None
 med=np.median(control,axis=0);control=np.array(control)
 leave=np.array([v-np.median(np.delete(control,i,axis=0),axis=0)for i,v in enumerate(control)])
 return ids,t,leave,target-med,med
if __name__=='__main__':
 rows=[];sample=[]
 for b in (2,1):
  ids,T,y,x,med=source(b)
  for j,tt in enumerate(T):
   r=y[:,j];n=len(r)
   fp=np.mean(r>-np.log(.85));tp=np.mean(r-np.log(.75)>-np.log(.85))
   passing=n>=30 and fp<=.05 and tp>=.85
   rows.append(dict(b=b,j=j,yr=tt+2016,n=n,fp=fp,tp=tp,use=int(passing),magshift=med[j]/conv,ratio=np.exp(x[j])if passing else '',**{'upper'+str(q):np.exp(np.percentile(r,q))for q in [95,97.5,99]},abs975=np.exp(np.percentile(abs(r),97.5)),worst=np.exp(np.percentile(abs(y).max(1),97.5))))
   sample.extend(dict(b=b,j=j,id=k,err=v)for k,v in zip(ids,r))
 dump('calibration',rows);dump('calib_ref',sample)
