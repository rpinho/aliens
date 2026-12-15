from scoring import *
def local(z,w):
 a=z.reshape(12,16,-1,w).copy();a-=np.median(a,3,keepdims=True)
 return (a/(1.4826022185*np.median(abs(a),3,keepdims=True))).reshape(z.shape)
def blocks(z):
 j=16384+round(hs[0]/df)+np.arange(-10,11)[:,None]*1280+np.arange(-512,513)
 a=z[:,:,j]
 print('block means',a.mean((0,1,3)).round(3))
 print('block scales',a.std((0,1,3)).round(3))
 print('over 7 counts',(a>7).sum((0,1,3)))
 print('top block peak relative Hz by scan',((a[:,:,20,:].sum(1).argmax(1)+j[20,0]-16384)*df).round(1))
def assess(z,k,tag):
 near=np.r_[0,-np.arange(5,257),np.arange(5,257)]
 for group in [slice(0,6),slice(6,12)]:
  for label,d in [('near',near),('full',D)]:
   a=cells(z[group],k[group],d=d).sum(1)
   sc,n,b,g=summary(a)
   print(tag,group.start,label,round(float(sc),5),b,n,g)
def insert(z,k):
 rng=np.random.default_rng(8473)
 for group in [slice(0,6),slice(6,12)]:
  disp=rng.choice(np.r_[-2304:-8,8:2305],4096,replace=False)
  v=cells(z[group],k[group],d=disp)
  base=cells(z[group],k[group]).sum(1)
  ref=base.sum(0)[1:];med=np.median(ref)
  thresh=med+4*1.4826022185*np.median(abs(ref-med))
  for amp in [0,1,2,4]:
   a=v.sum(1)+amp*16
   hit=(a.sum(0)>max(thresh,np.sort(ref)[-16]))&((a>np.median(base[:,1:],1)[:,None]).sum(0)>=4)
   direct=base.copy();direct[:,0]+=16*amp
   print('insert',group.start,amp,'true aperture pass, random passes',summary(direct)[-1],sum(hit))
def main():
 t,z,h=load()
 sky=SkyCoord([a['header']['src_raj']*15 for a in h],[a['header']['src_dej']for a in h],unit='deg')
 print('beam separation deg',sky.separation(target).deg.round(3))
 k=np.rint(predict(train(),t[:,None]+x)['local_circle']/df).astype(int)+16384
 idx=np.arange(12)[:,None];r=np.arange(16)[None,:]
 direct=np.array([[sum(z[i,j,k[i,j]-1:k[i,j]+2])for j in range(16)]for i in range(12)])
 assert np.allclose(direct,cells(z,k)[:,:,0])
 blocks(z)
 for label,data in [('raw',z),('tile128',local(z,128)),('tile1024',local(z,1024)),('time',z-np.median(z,(0,1)))]:
  assess(data,k,label)
 insert(z,k)
if __name__=='__main__':main()
