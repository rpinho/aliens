from controls import *
from pathlib import Path
import original as orig,json
def calculate(z,bins):
 u=np.arange(10)
 # paired indexing over observation and time
 def row(b):
  return sum(z[np.arange(3)[:,None],u[None,:],b+q]for q in (-1,0,1))/np.sqrt(3)
 s=row(bins)
 v=s.sum()/np.sqrt(30)
 rng=np.random.default_rng(3605)
 l=rng.integers(1,10,(4096,3,1));idx=(u+l)%10
 m=sum(z[np.arange(3)[None,:,None],idx,bins[None]+q]for q in (-1,0,1))/np.sqrt(90)
 a=int((m.sum((1,2))>=v).sum())
 rev=row(bins[:,::-1]).sum()/np.sqrt(30)
 delone=(s.sum()-s)/np.sqrt(29)
 delscan=(s.sum()-s.sum(1))/np.sqrt(20)
 sides={}
 for kind,h,k in [('near',17,700),('far',710,6300)]:
  shifts=np.r_[np.arange(-k,-h+1),np.arange(h,k+1)]
  offsets=bins[:,:,None]+shifts[None,None,:]
  score=sum(z[np.arange(3)[:,None,None],u[None,:,None],offsets+q]for q in (-1,0,1)).sum((0,1))/np.sqrt(90)
  sides[kind]=[int((score>=v).sum()),len(shifts),int(shifts[score.argmax()]),float(np.max(score))]
 return dict(held=float(v),exceed_4096=a,reverse=float(rev),individual=[float(delone.min()),float(delone.max())],pointing=delscan.tolist(),controls=sides)
def main():
 t=(np.arange(16)-7.5)*orig.d[0]['dt'];mask=np.arange(16)%3!=0
 raw=np.load('all.npz')['data'][1::2,mask].astype(float)
 z=np.stack([orig.normalize(i)for i in raw]);bins=[]
 for j in (1,3,5):
  f,r=orig.prediction(j)
  bins.append(8000+np.rint((f-orig.mid+r*t[mask])/orig.df).astype(int))
 bins=np.array(bins)
 # Fixed 3-bin score recovered by a third independent layout
 a=calculate(z,bins)
 assert abs(a['held']-3.457711)<.000001
 print(a);Path('challenge.json').write_text(json.dumps(a,indent=2)+'\n')
if __name__=='__main__':main()
