import numpy as np
def normalize(y,width):
 a=sum(np.roll(y,j,axis=-1)for j in range(-width//2+1,width//2+1))
 m=np.median(a,axis=-1,keepdims=True)
 d=np.median(abs(a-m),axis=-1,keepdims=True)
 assert (d>0).all()
 return np.clip((a-m)/(1.4826*d),-4.,4.)
def challenge():
 rng=np.random.default_rng(73321)
 good=wrong=scrambled=noise=0
 t=(np.arange(96)-47.5)*21
 u=np.arange(96);ix=np.arange(32)[:,None]
 for _ in range(64):
  slopes=rng.integers(70,191,(32,1))*.001
  mid=rng.integers(92,165,(32,1))
  line=mid+np.rint(slopes*t/-2.8355034).astype(int)
  y=rng.normal(size=(32,96,256))
  for off in [-1,0,1]:y[ix,u,line+off]+=1.5
  z=normalize(y,3)
  s=z[ix,u,line].sum(1)/np.sqrt(96)
  reject=z[ix,u,line+16].sum(1)/np.sqrt(96)
  null=z[ix,u,(line+rng.integers(0,256,line.shape))%256].sum(1)/np.sqrt(96)
  # local 7 x 7 recovery around grid, plus negative frequency controls
  best=np.zeros(32)-np.inf;dist=best.copy()
  for offset in range(-3,4):
   base=mid+np.rint((slopes+offset*.002)*t/-2.8355034).astype(int)
   for k in range(-3,4):
    test=z[ix,u,base+k].sum(1)/np.sqrt(96)
    dist=np.where(test>best,np.max(abs(base+k-line),axis=1),dist)
    best=np.maximum(best,test)
    noise+=int(np.sum(z[ix,u,base+k-16].sum(1)/np.sqrt(96)>7))
  good+=int(np.sum((s>7)&(dist<=2)))
  wrong+=int(sum(reject>7));scrambled+=int(sum(null>7))
 print('injections',good,'wrong',wrong,'scramble',scrambled,'wrong-grid crossings',noise,flush=True)
 assert good>=1946 and max(wrong,scrambled,noise)<21
if __name__=='__main__':challenge()
