from tied import *
from verify import planck,scale
def intervals(a,b):
 out=[]
 for x,y in sorted(zip(a,b)):
  if y<x:continue
  if not out or out[-1][1]<x:out.append([x,y])
  else:out[-1][1]=max(out[-1][1],y)
 return out
def test(tol):
 temp=np.arange(600,1601,10)
 ix=np.array([temp_index(t)for t in temp])
 m=planck(5000/temp,temp)/planck(5.,1000.)
 joined,dates=grouped('both',1.,tol,0)
 ans=[(0,np.inf)];per=[]
 for label,A,X,Y in joined+[modern(1.,1.25)]:
  cold=A[:,temp_index(230)]*9.13803
  warm=A[:,ix]*m
  for x,y in zip(X,Y):
   a=np.maximum(0,((x-cold)[:,None]/warm).max(0))
   b=((y-cold)[:,None]/warm).min(0)
   per.append((a,b))
   valid=intervals(a,b)
   ans=[(max(x,i),min(y,j))for x,y in ans for i,j in valid if max(x,i)<=min(y,j)]
 print('fixed area domains',tol,ans,flush=True)
 if not ans:return []
 l,h=max(ans,key=lambda q:q[1]-q[0]);k=(h+l)*.5
 rows=[];j=0
 for label,A,X,Y in joined+[modern(1.,1.25)]:
  for x,y in zip(X,Y):
   a,b=per[j];good=(a<=k)&(b>=k)
   opt=np.where(good)[0]
   if label=='modern':opt=np.array([i for i in opt if max(abs(optical(temp[i],230,1.,k*m[i],9.13803)))<=.1])
   if not len(opt):return []
   p=opt[len(opt)//2]
   val=A[:,ix[p]]*k*m[p]+A[:,temp_index(230)]*9.13803
   assert min(val-x)>-1.e-7 and min(y-val)>-1.e-7
   rows.append(dict(tol=tol,epoch=dates[j]if j<len(dates)else -1,a1000=k,tw=temp[p],amp=k*m[p],tlo=temp[opt[0]],thi=temp[opt[-1]]))
   j+=1
 return rows
def check():
 zz=np.array([1.,2.,-1.,4.]);assert intervals(zz,zz+[1,2,-1,1])==[[1,5]]
 sol=test(.05)+test(.1)
 if sol:write('area.csv',sol)
if __name__=='__main__':check()
