from signed import *
import io,concurrent.futures
def measure(jrow):
 i,row=jrow
 b=(Path(sys.argv[1])/f"{row['id']}.sci").read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha']
 assert int(row['id'])==int(r[i]['id'])
 img=fits.getdata(io.BytesIO(b),ext=1)
 xy=D[i,:,7:9]-1
 ok=good[i]&(xy.min(axis=1)>=18)&np.all(xy+18<np.array(img.shape)[::-1],axis=1)
 stars=np.where(ok)[0]
 x,y=np.rint(xy[stars]).astype(int).T
 dx,dy=xy[stars].T-np.array([x,y])
 Y,X=np.mgrid[-17:18,-17:18]
 radius=np.hypot(X-dx[:,None,None],Y-dy[:,None,None])
 raw=img[y[:,None,None]+Y,x[:,None,None]+X].astype(float)
 sky=np.nanmedian(np.where((radius>=12)&(radius<16),raw,np.nan),axis=(1,2))
 rate=raw-sky[:,None,None]
 d=np.full((len(sid),4),np.nan)
 for k,radius0 in enumerate([5,7,9]):
  w=np.clip(radius0+.5-radius,0,1)
  d[stars,k]=np.sum(w*rate,axis=(1,2))
  if 0 in stars and event[i]:
   m=np.flatnonzero(stars==0)[0]
   # Inject synthetic source loss at raw-pixel level, holding sky fixed.
   fake=raw[m]-.011*np.where(radius[m]<10,rate[m],0.)
   simulated=((fake-sky[m])*w[m]).sum()
   assert abs(simulated/d[0,k]-.989)<1e-10
 d[stars,3]=sky
 return d
def pack():
 items=list(zip(np.flatnonzero(old),json.load(open('sci16.json'))))
 assert len(items)==sum(old)
 with concurrent.futures.ThreadPoolExecutor(3)as pool:v=list(pool.map(measure,items))
 np.savez_compressed('ccd16.npz',val=np.stack(v),sid=sid,id=col('id',int)[old])
def dated():
 d=np.load('ccd16.npz');assert np.array_equal(d['sid'],sid)
 assert np.array_equal(d['id'],col('id',int)[old])
 for i,m in product(range(3),methods):
  y=np.full((len(visit),len(sid)),np.nan)
  rate=d['val'][:,:,i]
  for b in filters:
   k=old&(band==b)
   z=rate[k[old]]
   y[k]=correct(np.where(z>0,-np.log(z/col('exposure')[k,None]),np.nan),m)
  yield str(5+2*i),m,y
def sensitivities(a,m,y):
 # Leave out one UTC comparison date. Reference correction fixed as it was measured across dates.
 h=[]
 for key in [None,*np.unique(visit[old&~event]),'before','after']:
  o=old&~event
  if key=='before':o&=visit<20161102
  elif key=='after':o&=visit>20161102
  elif key is not None:o&=visit!=key
  vals=[]
  for b in filters:
   k=old&event&(band==b);dates=np.unique(visit[o])
   q=np.array([np.nanmedian(y[(visit==d)&(band==b),0])for d in dates])
   vals.append(np.nanmedian(y[k,0])-np.nanmedian(q))
  h.append(dict(ap=a,method=m,exclude=key if key is not None else'all',joint=np.mean(vals),gp=vals[0],rp=vals[1],ip=vals[2]))
 return h
def challenge(a,m,y):
 # Apply held-out visit center predictions vs control dates preserving aligned colors.
 results=[]
 for b in filters+['all']:
  months=np.unique(visit[old]);j=np.where(months==20161102)[0][0]
  pair=[]
  for d in months:
   members=[]
   for c in (filters if b=='all'else [b]):
    k=(visit==d)&(band==c)
    n=np.sum(k)//2
    q=y[k];members.append(np.nanmedian(q[-n:],axis=0)-np.nanmedian(q[:n],axis=0))
   pair.append(np.mean(members,axis=0))
  u=np.array(pair)
  v=u[j,0]
  results.append(dict(ap=a,method=m,band=b,diff=v,n=len(u)-1,daysover=int(np.sum(np.delete(u[:,0],j)>=v)),sigma=mad(np.delete(u[:,0],j)),med=central(np.delete(u[:,0],j)),nfield=np.isfinite(u[j,matched]).sum(),fieldover=np.sum(u[j,matched]>=v)))
 return results
def central(x):return np.nanmedian(x)
if __name__=='__main__':
 if len(sys.argv)>1:pack()
 dates=[];scores=[];tests=[];stress=[];night=[]
 rng=np.random.default_rng(9981)
 for a,m,y in dated():
  dates.append(abs_2016(y,a,m))
  keys=groups(y,True)['2016']
  for name in ['PDC','21']:
   out,rows=evaluate(rng,'2016',a,m,keys,y,name,'none');scores+=out;tests+=rows
  stress+=sensitivities(a,m,y)
  night+=challenge(a,m,y)
 for a,m in product(apps,methods):
  y=np.load(a+'_'+m+'.npz')['val']
  stress+=sensitivities(a,m,y)
  night+=challenge(a,m,y)
 write('check16.csv',dates);write('score16.csv',scores);write('test16.csv',tests);write('stress16.csv',stress);write('night16.csv',night)
