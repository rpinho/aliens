from analysis import *
def score(z,t):
 x=t[:,::2].reshape(len(t),-1)
 y=z[:,::2].reshape(len(t),-1)
 dx=x-x.mean(1,keepdims=True)
 m=(dx*y).sum(1)/(dx*dx).sum(1)
 b=y.mean(1)-m*x.mean(1)
 return m,b,z-(m[:,None,None]*t+b[:,None,None])
def lab():
 rng=np.random.default_rng(352)
 T=np.broadcast_to(322*np.arange(6)[:,None]+18.253611008*(np.arange(16)+.5),(4096,6,16))
 y=T*rng.uniform(-.1,.1,(4096,1,1))+rng.uniform(-5000,5000,(4096,1,1))
 y+=rng.uniform(-1.4,1.4,T.shape)
 def count(x):return int((abs(score(x,T)[2][:,1::2]).max((1,2))<3).sum())
 q=[count(y),count(rng.permuted(y,axis=2)),count(rng.uniform(-5000,5000,T.shape))]
 print('Synthetic registration broad failed',q);assert q==[4096,337,0]
 y=T*rng.uniform(.06,.1,(4096,1,1))*rng.choice([-1,1],(4096,1,1))+rng.uniform(-5000,5000,(4096,1,1))
 y+=rng.uniform(-1.4,1.4,T.shape)
 q=[count(y),count(rng.permuted(y,axis=2)),count(rng.uniform(-5000,5000,T.shape))]
 print('Synthetic registration restricted',q);assert q[0]>=3892 and max(q[1:])<41
def angle(p,q):
 a,b=np.radians([p['ra'],p['decl']]);c,d=np.radians([q['ra'],q['decl']])
 return np.degrees(np.arccos(np.clip(np.sin(b)*np.sin(d)+np.cos(b)*np.cos(d)*np.cos(a-c),-1,1)))
def run(base):
 lab()
 s=[r for r in csv.DictReader(open(base/'spans.csv'))if r['case']=='F22-04']
 data=np.load(base/'windows.npz')
 a=np.stack([data['F22-04_'+r['scan']]for r in s]).astype(float)
 t=np.array([float(r['tstart'])for r in s]);tt=(t-t[0])[:,None]*86400+18.253611008*(np.arange(16)+.5)
 jj=a.argmax(-1);f=df*(jj-2048)+float(s[0]['center_error_Hz'])
 j=jj[:,:,None]+np.arange(-4,5)
 w=np.maximum(0,np.take_along_axis(a,j,-1)-np.median(a,axis=-1,keepdims=True))
 fw=((j-2048)*w).sum(2)/w.sum(2)*df+float(s[0]['center_error_Hz'])
 headers=[json.load(open(base/'records'/(r['scan']+'.json')))for r in s]
 with open('wide.csv','w')as fo:
  wr=csv.writer(fo);wr.writerow('mode name angular_deg slope intercept median_residual max_abs_hz'.split())
  for tag,q in [('peak',f),('centroid',fw)]:
   m,b,res=score(q[None],tt[None])
   print(tag,m,b,abs(res[0][1::2]).max());assert .06<=abs(m[0])<=.1
   assert abs(np.polyfit(tt[::2].ravel(),q[::2].ravel(),1)[0]-m[0])<1e-10
   for r,h,d in zip(s,headers,res[0]):wr.writerow([tag,r['target'],*[round(float(v),6)for v in (angle(headers[0],h),m[0],b[0],np.median(d),max(abs(d)))]])
 x=10*np.log10(a);x=x-np.median(x,axis=-1,keepdims=True);z=x/(1.4826*np.median(abs(x),axis=-1,keepdims=True))
 g=grid(tt);offsets=np.random.default_rng(894).choice(np.r_[-1910:-250,251:1911],2048,replace=False)
 records=[]
 for d in np.array_split(offsets,64):
  ok,on,v,m,start=search(z[:,:,2048+d[:,None]+np.arange(-122,123)].transpose(2,0,1,3),g)
  for i in range(len(d)):
   j=2048+int(d[i])+int(start[i])+np.rint(tt*m[i]/df).astype(int)
   test=np.take_along_axis(z,j[:,:,None]+np.arange(-1,2),axis=-1).clip(-5,5).mean((1,2))
   assert max(abs(v[i]-test))<1e-8
   if ok[i]:records.append(int(d[i]+start[i]))
 u=np.array(sorted(set(records)));splits=np.split(u,np.flatnonzero(np.diff(u)>20)+1)
 print(len(records),'passing from',len(u),'distinct starts, groups within 20 bins',[(int(t.min()),int(t.max()))for t in splits])
 assert len(records)==828
if __name__=='__main__':run(Path(sys.argv[1])if len(sys.argv)>1 else Path('../radio_recovery'))
