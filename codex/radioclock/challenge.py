from ridge import *
def aliases(t,f):
 periods=np.array([4,8,16,32,64,128,256])
 def concentration(a):
  resid=(a-np.polyval(np.polyfit(t,a,1),t))/abs(DF)
  return abs(np.exp(2j*np.pi*resid[:,None]/periods).mean(0))
 print('periods',periods)
 print('frequency residual phase',concentration(f).round(4))
 f=f.copy();f[10]=np.interp(t[10],t[[9,11]],f[[9,11]])
 print('sensitivity replacing scan 36',concentration(f).round(4))
 for deg in [2,3,4,5]:
  smooth=np.polyval(np.polyfit(t,f,deg),t)
  print('smooth only polynomial degree',deg,concentration(smooth).round(4))
def neighbors():
 t,k,y=load();delta=np.r_[0,np.arange(-18,0)*360,np.arange(1,19)*360]
 ii=np.repeat(np.arange(32),len(delta))
 win=cuts(y,k,ii,np.tile(delta,32))
 r=ridge(win,1.).reshape(32,-1,5)
 f=(k[:,None]-8192+r[:,:,0])*DF
 aliases(t,f[:,0])
 slope=(f[2:]-f[:-2])/(t[2:,None]-t[:-2,None])
 pred=f[:-2,:,None]+(t[1:-1,None,None]-t[:-2,None,None]+x)*slope[:,:,None]
 ix=np.rint(pred/DF).astype(int)+8192+delta[None,:,None]
 assert 0<ix.min()<ix.max()<16383
 a=sum(y[np.arange(1,31)[:,None,None],np.arange(16)[None,None,:],ix+j]for j in [-1,0,1]).sum(2)/np.sqrt(48)
 print('leave out rank wins of 30',((a[:,1:]>=a[:,:1]).sum(1)==0).sum())
 print('scan, center prediction Hz, actual minus prediction Hz, standardized sum, decoys at least as strong')
 for j in range(30):
  fp=pred[j,0].mean()
  print(j+27,round(fp,3),round(f[j+1,0]-fp,3),round(a[j,0],3),int((a[j,1:]>=a[j,0]).sum()))
 local=r[1:-1,0,1];d=slope[:,0]
 from scipy.stats import spearmanr
 print('median abs difference Hz/s, Spearman',np.median(abs(local-d)).round(6),round(spearmanr(local,d).statistic,6))
 weak=(r[:,0,2]<=r[:,1:,2].max(1))
 bad=weak[1:-1]|weak[:-2]|weak[2:]
 for row in [bad,~bad]:
  print('subset',np.arange(27,57)[row], 'median abs difference',np.median(abs(local[row]-d[row])).round(6),'Pearson',np.corrcoef(local[row],d[row])[0,1].round(5))
def distortion():
 t,k,y=load();rng=np.random.default_rng(18381)
 n=4096;i=rng.integers(0,31,n)
 d=t[i+1]-t[i]
 a=rng.uniform(.09,.15,n)
 offset=rng.integers(400,6450,n)*rng.choice([-1,1],n)
 phase=rng.uniform(0,2*np.pi,n)
 split=rng.uniform(2,4,n)
 v0=rng.uniform(-30,30,n)
 mask=np.arange(n)%2==0
 fits=[]
 for h in [0,1]:
  time=h*d[:,None]+x[None,:]
  center=v0[:,None]+a[:,None]*time/DF
  sin=np.sin(2*np.pi*time/530+phase[:,None])
  # True smooth frequency, or symmetric frequencies with changing relative strengths.
  dat=cuts(y,k,i+h,offset)
  dat[mask]+=6*np.exp(-.5*((V[None,None,:]-(center[mask]+1.75*sin[mask])[:,:,None])/1.2)**2)
  for sign in [-1,1]:
   dat[~mask]+=4*(1+sign*.85*sin[~mask,:,None])*np.exp(-.5*((V[None,None,:]-center[~mask,:,None]-split[~mask,None,None]*sign/2)/1.)**2)
  fits.append(ridge(dat,1))
 b,c=fits
 mismatch=abs(c[:,0]-b[:,0]-.5*d*(b[:,1]+c[:,1])/DF)
 for case,m in [('sinusoidal',mask),('changing doublet',~mask)]:
  print(case,'N, >2, median p95 max',m.sum(),sum(mismatch[m]>2),np.percentile(mismatch[m],[50,95,100]).round(4))
if __name__=='__main__':neighbors();distortion()
