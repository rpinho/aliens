from explore import *
def grouped(mode,scale,tol,off):
 source=list(blocks(mode,scale,tol,off))
 time=[float(q['mjd'])for p in ['visits.csv','neowise.csv']for q in read(p)]
 assert len(time)==37 and [int(q['vid'])for q in read('neowise.csv')]==[v for v in range(21)if v!=16]
 when=np.array([float(r['mjd'])for r in read('allsky_4band_p1bs_psd.csv')])
 time.extend([np.median(when[when<55300]),np.median(when[when>=55300])])
 assert len(time)==39
 rows=[]
 for name,z,left,right in source[:2]:
  for l,r in zip(left,right):
   bounds=np.full((2,4),[-np.inf,np.inf][:1]);bounds[1,:]=np.inf
   bounds[0,:len(l)]=l;bounds[1,:len(r)]=r
   rows.append(bounds)
 data=np.array(rows)
 times=np.array(time);used=np.zeros(len(rows),bool)
 table=[];names=[]
 for i in np.argsort(times):
  if used[i]:continue
  take=abs(times-times[i])<5
  assert not used[take].any()
  used[take]=True
  left,right=data[take,0].max(0),data[take,1].min(0)
  table.append((left,right));names.append(times[i])
 A=source[1][1]
 joined=[]
 for m,ix in [(2,range(2,len(table))),(4,range(2))]:
  x=np.array([table[j]for j in ix])
  assert np.isfinite(x[:,:,:m]).all() and np.isinf(x[:,:,m:]).all()
  joined.append(('joined'+str(m),A[:m],x[:,0,:m],x[:,1,:m]))
 joined.append(source[-1])
 return joined,np.r_[names[2:],names[:2],float(read('fp_psc.csv')[0]['jdate'])-2400000.5]
def certify(mode,star,tol,off,fac,i,b,joined):
 t=warm[i];k=cool[i]
 amps=[];errors=[]
 for name,A,x,y in joined+[modern(star,fac)]:
  a=A[:,iw[i]];c=A[:,ic[i]]
  low=np.maximum(0,((x-b*c)/a).max(1));high=((y-b*c)/a).min(1)
  if not (low<=high+1.e-7).all():return None
  mid=(low+high)*.5
  pred=mid[:,None]*a+b*c
  assert (pred>=x-1.e-7).all() and (pred<=y+1.e-7).all()
  amps.extend(mid.tolist())
  if name=='modern':
   _,obs=infrared()
   ratio=(pred+star*A[:,0])/obs
   errors.append(max(ratio.max(),1/ratio.min()))
 residual=optical(t,k,star,amps[-1],b);der=max(abs(residual))
 return amps,errors[0],der
def tests():
 rows=[];solutions=[];out=[]
 for star,tol,off in [(s,t,0.)for s in [1.,.95,1.05]for t in [.05,.1]]+[(1.,t,d)for t in [.05,.1]for d in [-.05,.05]]:
  joined,dates=grouped('both',star,tol,off)
  lo,hi=combine(joined)
  for fac in [1.25,1.15]:
   a,b=addmod(lo,hi,star,fac)
   good=matched(a,b);certified=[]
   for i in good:
    coldamp=(a[i]+b[i])/2
    check=certify('both',star,tol,off,fac,i,coldamp,joined)
    if not check:continue
    amps,worst,delta=check
    if delta>.10:continue
    certified.append(i)
    solutions.append(dict(star=star,tol=tol,off=off,fac=fac,tw=warm[i],tc=cool[i],cold=coldamp,modern=amps[-1],first=min(amps[:-1]),last=max(amps[:-1]),worst=worst,opt=delta))
    if star==1 and tol==.05 and off==0 and warm[i]==1000 and cool[i]==230:
     out.extend(dict(mjd=tm,amp=v)for tm,v in zip(np.r_[dates,-1],amps))
   low,high=span(warm[certified]);c0,c1=span(cool[certified])
   rows.append(dict(star=star,tol=tol,off=off,fac=fac,groups=len(dates),ir=len(good),verified=len(certified),Tmin=low,Tmax=high,Cmin=c0,Cmax=c1,nominal=np.sum(warm[certified]==1150)))
 write('joined.csv',rows)
 if solutions:write('solutions.csv',solutions)
 if out:write('candidate_history.csv',out)
if __name__=='__main__':tests()
