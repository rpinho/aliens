"""Check actual first-to-last same-direction displacements without fitting straight lines."""
from motion import *
def endpoint():
 s,d,ids=get()
 u=pm(s[STAR])/np.linalg.norm(pm(s[STAR]))
 rows=[]
 for b in (1,2):
  for direction in (1,0):
   a=d[STAR,b];a=a[a[:,3]==direction];start,stop=a[0],a[-1];yrs=stop[0]-start[0]
   vals={}
   for k in ids:
    r=d[k,b];r=r[r[:,3]==direction]
    p=r[np.abs(r[:,0]-start[0])<.15];q=r[np.abs(r[:,0]-stop[0])<.15]
    if len(p)!=1 or len(q)!=1:continue
    vals[k]=(q[0][1:3]-p[0][1:3])-(q[0,0]-p[0,0])*pm(s[k])
   others=np.array([q for k,q in vals.items() if k!=STAR])
   shift=np.median(others,axis=0)
   diff=stop[1:3]-start[1:3]-shift
   delta=diff@u
   pred=yrs*(pm(s[STAR])@u)
   upper=np.max(abs((others-shift)@u))
   rows.append(dict(band=b,direction=direction,n_ctrl=len(others),start=start[0]+2016,stop=stop[0]+2016,delta=delta,pred=pred,fraction=delta/pred,gap=delta-pred/2,reference_max=upper))
 dump('pairs',rows)
 return rows
if __name__=='__main__':endpoint()
