from assess import *
from scipy.optimize import linear_sum_assignment
def get(p):
 d=defaultdict(list)
 for tag in ['first_','first4_']:
  for r in read(tag+p):
   k=r['source'];b=int(r['detector'])
   if k not in A or b not in [1,2,4] or float(r['peak_snr'])<15:continue
   w=float(r['wavelength']);t=float(r['mjd'])
   if not windows[b][0]<=w<=windows[b][1] or interval(t)<0:continue
   d[b,k].append((w,float(r['aperture']),float(r['epsf']),interval(t),int(r['frame'])+1000))
 return {k:np.array(sorted(v))for k,v in d.items()}
def merge(o,v):
 return {k:np.array(sorted([tuple(j) for j in list(o.get(k,[]))+list(v.get(k,[]))])) for k in set(v)|set(o)if k[0]in [1,2,4]}
def pair(a,b):
 first,last=a[a[:,3]==0],a[a[:,3]==1]
 tw=np.abs(first[:,None,0]-last[None,:,0])
 i,j=linear_sum_assignment(np.where(tw<.025,tw,1.e4))
 sel=tw[i,j]<.025;i=i[sel];j=j[sel]
 return first[i],last[j]
def checks():
 S,T=get('field'),get('object')
 F,O=source('field'),source('object')
 scores=[];pairs=[]
 for name,D,V in [('original',S,T),('repeat',F,O),('combined',merge(S,F),merge(T,O))]:
  for b in [1,2,4]:
   if (b,ID)not in V:continue
   t=V[b,ID];z=periods(t,b)
   if z:
    field={s:r for (d,s),p in D.items()if d==b and 'bright'in group(s,b)and(r:=periods(p,d))}
    for method in ['linear','quad']:
     def val(a):
      y=[integrate(v,b,method,0,1)for v in a[:2]]
      return y[0]/y[1]
     r=val(z);M=np.array([val(q)for q in field.values()])
     y=r/np.median(M,axis=0)
     scores.append(dict(split=name,b=b,method=method,n=len(M),a=y[0],p=y[1]))
   c,d=pair(t,b)
   if len(c)<2:continue
   num=[];den=[]
   for (u,s),p in D.items():
    if u!=b or 'bright'not in group(s,u):continue
    a,e=pair(p,u)
    if len(a)<2:continue
    den.append(np.median(a[:,1:3]/e[:,1:3],axis=0))
   if not den:continue
   q=np.median(c[:,1:3]/d[:,1:3],axis=0)/np.median(den,axis=0)
   pairs.append(dict(split=name,b=b,n=len(den),pairs=len(c),dmax=np.max(abs(c[:,0]-d[:,0])),a=q[0],p=q[1]))
 save('splits',scores);save('nearest',pairs)
if __name__=='__main__':checks()
