from detect import *
def fluxpos(m,p):
 return np.stack([m[...,v['y']-y0,v['x']-x0]for v in p],axis=-1)
def fullmax(m):
 n=len(m)
 o=[]
 for s in np.array_split(signs(n),128):
  o.append(np.max(s@m.reshape(n,-1),axis=1)/n)
 return np.concatenate(o)
def aperture(im,x,y):
 yv,xv=np.mgrid[-36:37,-36:37];r2=xv**2+yv**2
 p=im[y-36:y+37,x-36:x+37]
 return (p[r2<=20**2]-np.median(p[(r2>26**2)&(r2<=36**2)])).sum()/5.58130718
def test():
 p=norm('frozen.json')['peaks']
 v=frames(1)
 f=np.empty((14,*v.shape[1:]));f[1::2]=v
 held=np.array([maps(z).mean(0) for z in v[:,0]])
 z=fluxpos(held,p)
 hs=(signs(7)@z)/7
 print('held scores',hs[-1], 'family counts',(hs.max(1)[:,None]>=hs[-1]-1e-7).sum(0),'of 128')
 print('held peaks (diagnostic only)',peaks(held.mean(0)))
 print('held all-field count',np.sum(maxima(held)>=hs[-1,0]-1e-7))
 f[::2]=frames(0)
 b=np.array([maps(z)for z in f[:,0]])
 m=b.mean(1)
 np.save('m.cache.npy',m)
 np.save('f.cache.npy',f[:,0])
 q=fullmax(m);np.save('q.cache.npy',q)
 vals=fluxpos(m,p)
 np.savetxt('events.csv',vals,fmt='%.6f',delimiter=',',header='candidate1,candidate2,candidate3,candidate4',comments='')
 print('unsplit peaks',peaks(m.mean(0)))
 print('unsplit primary',vals.mean(0),'global counts',np.sum(q[:,None]>=vals.mean(0)-1e-7,axis=0),'of',len(q))
 print('global thresholds',np.quantile(q,[.5,.95,.99]))
 print('signs',(vals>0).sum(0),'sem',vals.std(0,ddof=1)/np.sqrt(len(vals)))
 print('chronological halves',vals[:7].mean(0),vals[7:].mean(0))
 print('per beam',fluxpos(b.mean(0),p))
 print('wrong sign maxima')
 for ss in [[1,1,-1,-1],[1,-1,1,-1],[1,-1,-1,1]]:
  ww=(np.array(ss)@b.mean(0).reshape(4,-1)/4).reshape(m.shape[1:])
  print(ss,ww.max(),fluxpos(ww,p))
 print('HCYCLES',fluxpos(maps(f[:,1].mean(0)).mean(0),p))
 for psf in t:
  print('standard',fluxpos(maps(f[:,0].mean(0),filt(psf)).mean(0),p))
 for j in [slice(0,None,2),slice(1,None,2),slice(None)]:
  img=f[j,0].mean(0)
  print('aperture',np.array([[s*aperture(img,v['x']+x,v['y']+y) for (x,y),s in zip(offset,sign)] for v in p]).mean(1))
if __name__=='__main__':test()
