from ridge import *
def report():
 t,k,y=load();dt=np.diff(t)
 offsets=np.r_[0,np.arange(-18,0)*360,np.arange(1,19)*360]
 ii=np.repeat(np.arange(32),len(offsets));off=np.tile(offsets,32)
 win=cuts(y,k,ii,off)
 a=ridge(win,1.).reshape(32,-1,5)
 b=ridge(win[off==0],.65)
 f=(k-8192+a[:,0,0])*DF
 v=a[:,0,1]
 slope=np.diff(f)/dt
 error=(np.diff(f)-.5*(v[1:]+v[:-1])*dt)/abs(DF)
 alt=(np.diff((k-8192+b[:,0])*DF)-.5*(b[1:,1]+b[:-1,1])*dt)/abs(DF)
 r=np.r_[np.nan,(f[2:]-f[:-2])/(t[2:]-t[:-2]),np.nan]
 print('scan, relative Hz, local slope, central finite difference, score, as good of 36 windows, stationary max, negative max, mismatch in bins from previous scan, width .65 mismatch')
 for j in range(32):
  print(j+26,round(f[j],4),round(v[j],6),round(r[j],6),round(a[j,0,2],3),sum(a[j,1:,2]>=a[j,0,2]),round(a[j,0,3],2),round(a[j,0,4],2),round(error[j-1],3)if j else '-',round(alt[j-1],3)if j else '-')
 print('join abs median, max, >2 count',np.median(abs(error)).round(3),abs(error).max().round(3),sum(abs(error)>2))
 print('block boundaries',error[np.r_[32,38,44,50,56]-26].round(3))
 print('narrow alternative >2 count',sum(abs(alt)>2))
 print('finite slope correlation',np.corrcoef(v[1:-1],r[1:-1])[0,1].round(5))
 def loss(q):
  return np.median(abs(.5*(q[...,1:]+q[...,:-1])-slope)*dt/abs(DF),axis=-1)
 rng=np.random.default_rng(191)
 for name,arr in [('cyclic',np.array([np.roll(v,j)for j in range(1,len(v))])),('random',rng.permuted(np.broadcast_to(v,(4096,len(v))),axis=1)),('constant',np.full((1,len(v)),(f[-1]-f[0])/(t[-1]-t[0])))]:
  z=loss(arr)
  print(name,'at least as good',sum(z<=loss(v)),'of',len(arr),np.percentile(z,[0,50,100]).round(5))
 periods=np.array([4,8,16,32,64])
 resid=(f-np.polyval(np.polyfit(t,f,1),t))/abs(DF)
 amp=abs(np.exp(2j*np.pi*resid[:,None]/periods).mean(0))
 phase=rng.uniform(0,64,(4096,len(v)))
 null=abs(np.exp(2j*np.pi*phase[:,:,None]/periods).mean(1)).max(1)
 print('periods',periods,'phase concentration',amp.round(5),'max controls at least as good',sum(null>=max(amp)))
 print('raw residual channels',resid.round(2))
 print('strongest translated searches, median score',np.median(a[:,1:,2].max(1)).round(4))
 print('slope disagreement >0.01 Hz/s by width',sum(abs(v-b[:,1])>.01))
if __name__=='__main__':report()
