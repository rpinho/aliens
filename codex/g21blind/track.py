import numpy as np
def normalize(p):
 x=np.log(p.astype('f8'))
 x-=np.median(x,axis=1)[:,None]
 x/=1.4826*np.median(abs(x),axis=1)[:,None]
 x=np.clip(x,-6,6)
 return x,np.add.reduce([np.roll(x,k,axis=1) for k in range(-2,3)])/5
def test(p,t,on,df,prior,err=0):
 x,y=normalize(p)
 m=p.shape[1]//2
 slopes=prior+np.arange(-30,31)*.002
 u=slopes[:,None]*t[None,:]/df-err/df
 bins=np.rint(u).astype(int)+m
 assert bins.min()>122 and bins.max()<2*m-122
 scores=np.zeros((61,241))
 for j in np.where(on)[0]:scores+=y[j,bins[:,j,None]+np.arange(-120,121)]
 b,c=np.unravel_index(np.argmax(scores),scores.shape)
 slope=slopes[b];off=c-120
 j=np.arange(len(t));idx=bins[b]+off
 z=y[j,idx];oo=z[~on].reshape(-1,16).mean(1)
 left=max(-1500,2-idx[~on].min());right=min(1500,2*m-2-idx[~on].max())
 sh=np.arange(left,right+1);sh=sh[abs(sh)>=250]
 assert len(sh)>100
 controls=y[j[~on,None],idx[~on,None]+sh].mean(0)
 direct=x[j[:,None],idx[:,None]+np.arange(-2,3)].mean(1)
 assert np.max(abs(z-direct))<1.e-10
 a=z[on].mean();o=oo.mean();frac=np.mean(controls>=o)
 return [slope,off,a,o,int(sum(oo>.45)),len(sh),frac,int(a>.75 and o>.6 and sum(oo>.45)>=2 and frac<.01),*oo]
