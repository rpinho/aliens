from controls import *
from pathlib import Path
import original as orig
import hashlib,json,csv,re
from scipy.ndimage import median_filter
read=lambda f:json.loads(Path(f+'.json').read_text())
def run():
 d=read('headers')[:6];arc=read('archive')[:6]
 for h,a in zip(d,arc):
  stamp=re.search(r'guppi_(\d+)_(\d+)_',a['url'])
  assert abs(h['mjd']*86400-(int(stamp[1])*86400+int(stamp[2])))<.001
 assert '57529_33332_HIP100064' in arc[0]['url']
 ref=read('reference')
 dt=d[0]['dt'];df=d[0]['df'];mid=d[0]['mid']
 sec=np.array([round((h['mjd']-d[0]['mjd'])*86400,3) for h in d])
 anchors=np.array([ref[str(i)][0] for i in range(0,6,2)])
 error=anchors[0]+.051*sec[::2]-anchors
 print('printed drift misses Hz',error)
 # Predictions from adjacent on-target measurements, in descending channel order.
 tau=sec[1::2,None]+(np.arange(16)-7.5)*dt
 k=np.array([0,1,1])[:,None]
 f=anchors[k]+(anchors[k+1]-anchors[k])*(tau-sec[::2][k])/(sec[::2][k+1]-sec[::2][k])
 centers=np.rint((f-mid)/df).astype(int)+8000
 raw=np.load('all.npz')['data'];assert raw.shape==(6,16,16001)
 assert hashlib.sha256(raw[:,::3].tobytes()).hexdigest()==Path('first.sha').read_text().strip()
 p=raw[1::2].astype('f8');x=p-median_filter(p,size=(1,1,301),mode='nearest')
 z=x/np.median(abs(x),axis=-1,keepdims=True)/1.4826
 old=np.arange(16)%3==0
 out=[]
 for name,mask in [('old',old),('hold',~old),('all',np.ones_like(old))]:
  for w in [3,1,5,9]:
   q,n,v,pas=score(vote(z[:,mask],centers[:,mask],w))
   orig.t=(np.arange(16)[mask]-7.5)*dt
   a=np.stack([orig.track(z[j,mask],*orig.prediction(j*2+1),w//2) for j in range(3)])
   assert np.allclose(v,a[:,6400],atol=1e-8)
   b=a.sum(0)/np.sqrt(3)
   assert n==(b[6400+offs[1:]]>=b[6400]).sum()
   out.append([name,w,*np.round(v,6),round(float(q),6),n,int(pas)])
   if name=='old' and w==3:assert abs(q-2.2855511662337267)<1.e-5 and n==29
   if w==3:print(out[-1])
 with open('recheck.csv','w')as fp:
  c=csv.writer(fp,lineterminator='\n');c.writerow('group channels first second last pooled equal_higher passes'.split());c.writerows(out)
 with open('expect.csv','w')as fp:
  c=csv.writer(fp,lineterminator='\n');c.writerow('sec anchor_hz published_law_error_hz'.split());c.writerows(zip(sec[::2],anchors,np.round(error,5)))
if __name__=='__main__':run()
