from design import *
err=float(source['best_rotation_period_error'])
def test(t,k,y,label,subset,mode):
 s=years(t)
 h=np.c_[groups(k),groups(s)]
 if mode=='camera_season':
  h=groups([str(u)+str(v)for u,v in zip(k,s)])
 if mode=='slopes':
  h=np.c_[h,(t[:,None]-2458970.5-(np.unique(s)-2020)*365.25)*groups(s)/90.]
 w=1/np.sqrt(np.unique(t.astype(int),return_inverse=True,return_counts=True)[2][np.unique(t.astype(int),return_inverse=True)[1]])
 if mode=='flat':w=np.ones_like(w)
 U,d,V=np.linalg.svd(h*w[:,None],full_matrices=False)
 U=U[:,d>1.e-8]
 y=y*w
 y-=U@(U.T@y)
 periods=np.linspace(P-3*err,P+3*err,301)
 m=design(t,1/periods).reshape(len(w),-1)*w[:,None]
 x=(m-U@(U.T@m)).reshape(len(w),-1,2).transpose(1,0,2)
 C=np.linalg.pinv(x)@y
 aa=np.linalg.norm(C,axis=1)
 if mode=='default':assert abs(calculate(project(t,k),y/w)[0]-aa[150])<1.e-8
 dist=np.linalg.norm(C-[A,B],axis=1)
 rng=np.random.default_rng(7432)
 a=rng.uniform(0,2*np.pi,8192)
 z=amp*np.column_stack([np.cos(a),np.sin(a)])
 assert np.linalg.norm(z+C[150],axis=1).min()>=amp-aa.max()-1.e-10
 return dict(source=label,subset=subset,variant=mode,nominal=aa[150],min_amp=aa.min(),max_amp=aa.max(),min_dist=dist.min(),min_after_injection=max(0,amp-aa.max()))
def main():
 out=[]
 for label in ['ASASg','zg','zr']:
  t,y,k=ground(label)
  for subset,ok in [('future',t>end),('2026',years(t)==2026),('early',t<=end)]:
   if sum(ok)<30:continue
   for mode in ['default','camera_season','slopes','flat']:
    out.append(test(t[ok],k[ok],y[ok],label,subset,mode))
 save('robust',out)
if __name__=='__main__':main()
