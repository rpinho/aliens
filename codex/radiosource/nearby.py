from common import *
sys.path.insert(0,str(sibling('mlc8').resolve()))
import method as m
from scipy.stats import rankdata
def search(a,base,w):
 v=zscore(a);n=v.shape[2]//2
 if w==3:v=(v+np.roll(v,1,2)+np.roll(v,-1,2))/np.sqrt(3)
 best=np.full(len(a),-np.inf);k=np.zeros(len(a),int);r=np.zeros(len(a))
 for rate,offs in zip(m.rates,m.offsets):
  p=sum(v[:,j,n+off-2000:n+off+2000]for j,off in enumerate(offs))/4
  pos=p.argmax(1);val=p.max(1);up=val>best
  k[up]=pos[up]-2000+base;r[up]=rate;best[up]=val[up]
 return k,r,best
def active(v,k):
 ix=np.rint(k).astype(int)[:,None,None]+np.arange(-65,66)
 a=v[np.arange(32)[:,None,None],np.arange(16)[None,:,None],ix]
 z=(a[:,:,:-2]+a[:,:,1:-1]+a[:,:,2:])/np.sqrt(3)
 j=z.argmax(2);strong=z.max(2)>7
 d=np.diff(j,axis=1)
 return d,strong[:,1:]&strong[:,:-1]
def nearby():
 extras=np.load('extra.npz')
 archive={}
 for key,ref in [('bands','band.npz'),('mirror','mirror.npz')]:
  v=np.load(sibling('radiostability')/ref)['y']
  archive[key]=np.concatenate([extras[key][:1],v,extras[key][1:]])
 a=archive['bands'];y,q,r,score=rawcenter()
 p,s,strength=search(a,650000,3);one,_,_=search(a,650000,1)
 print('companion widths agree within 2 bins',sum(abs(one-p)<=2))
 for w in [1,3]:
  _,__,peak=search(archive['mirror'],303703,w)
  print('mirror width',w,'max old new, scans above 8',peak[old].max().round(3),peak[new].max().round(3),sum(peak>8))
 print('scan MLc8center slope score companion slope score separation Hz singlebin diff')
 for i in range(32):
  print(i+26,round(q[i],2),round(r[i],3),round(score[i],2),p[i],round(s[i],3),round(strength[i],2),round((p[i]-q[i])*DF,2),p[i]-one[i])
 hip=np.r_[7,9,11];rest=np.setdiff1d(old,hip)
 f0=1926269531.25+(70992297-mid)*DF
 ratio=np.median((f0+DF*q[hip])/(f0+DF*p[hip]))
 sep=np.median(q[hip]-p[hip])
 print('spacing',round(sep,5),round(abs(DF)*sep,3),'ratio',round(ratio,10))
 for label,centers,drift in [('additive',p+sep,s),('ratio',((f0+DF*p)*ratio-f0)/DF,s*ratio)]:
  for group in [hip,rest,new]:
   u=group
   e=centers[u]-q[u]
   val=m.ap(y[u],(centers[u,None]-mid)*DF+drift[u,None]*x)
   a1,b1,n1,g1,v=m.stats(val)
   print(label,len(u),'center within two',sum(abs(e)<=2),'score, rank, positive scans, pass',round(a1,5),b1,sum(v>0),g1,'error q10/50/90 channels',np.percentile(e,[10,50,90]).round(2))
 md,mg=active(y,q-mid+8192)
 cd,cg=active(zscore(a),p-647000)
 match=mg&cg
 print('common strong, jumps MLc8, companion, both',match.sum(),sum((abs(md[match])>4)),sum((abs(cd[match])>4)),sum((abs(md[match])>4)&(abs(cd[match])>4)))
 rng=np.random.default_rng(1946)
 ix=rng.permuted(np.broadcast_to(np.arange(15),(4096,32,15)),axis=2)
 jumps=np.take_along_axis(((abs(cd)>4)&cg)[None,:,:],ix,axis=2)
 common=(jumps&((abs(md)>4)&mg)[None,:,:]).sum((1,2))
 print('clock shuffles at least observed jump count',sum(common>=((abs(md)>4)&(abs(cd)>4)&match).sum()))
 # Shuffle complete observations within contiguous six-scan blocks, endpoints fixed.
 orders=np.tile(np.arange(32),(4096,1))
 for k in range(1,31,6):
  orders[:,k:k+6]=rng.permuted(orders[:,k:k+6],axis=1)
 for name,u,v in [('slope',r,s),('amplitude',score,strength)]:
  l=rankdata(u)-16.5;w=rankdata(v)-16.5
  val=l@w/(w@w);null=w[orders]@l/(w@w)
  print(name,'rank corr, as large absolute',round(val,4),sum(abs(null)>=abs(val)))
 if match.sum():
  a0=md[match];b0=cd[match]
  rho=np.corrcoef(a0,b0)[0,1]
  pairs=rng.permuted(np.broadcast_to(b0,(4096,len(b0))),axis=1)
  print('within-scan adjacent shifts, correlation, pair permutations at least as large',round(rho,4),sum(abs((pairs-b0.mean())@(a0-a0.mean()))>=abs((b0-b0.mean())@(a0-a0.mean()))-1e-9))
if __name__=='__main__':nearby()
