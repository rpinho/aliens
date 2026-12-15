from evaluate import *
def testrows():
 # 255 alternative within-scan time orders per example, conservative reduced-scale upper rank of 1/256.
 k=np.array(json.load(open('forecast.json'))['joint2']['channels'])+320
 rng=np.random.default_rng(922);hits=np.zeros((4,3),int);n=2048
 for i in range(n):
  p=rng.normal(size=(6,16,512));v=p.copy();v[a,r,k]+=5
  q=p.copy();q[a,r,k[a,rng.random(k.shape).argsort(-1)]]+=5
  ix=rng.random((255,6,16)).argsort(-1);rows=k[a,ix]
  for j,m in enumerate([v,q,p,np.roll(v,20,-1)]):
   z=smooth(m,3);cand=z[a,r,k];s=statistic(cand)
   ok=(cand>0).sum()>=64 and (np.median(cand,axis=1)>0).sum()>=5 and (statistic(z[a,r,k[order]])>=s).sum()<=3
   row=(statistic(z[a,r,rows])>=s).sum()==0
   hits[j]+=[ok,row,ok and row]
 print('planted, row-scrambled, noise, shifted x reduced, row only, both',hits.tolist(),flush=True)
 assert hits[0,-1]>=1946 and hits[1:,-1].max()<21
if __name__=='__main__':testrows()
