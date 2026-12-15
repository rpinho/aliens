from verify import *
def assess():
 f=np.load('f.cache.npy');m=np.load('m.cache.npy')
 p=norm('frozen.json')['peaks']
 for n in [2,3,4,5,7,14]:
  s=np.stack([a.sum(0)for a in np.array_split(m,n)])*n/14
  a=fullmax(s) if n==14 else maxima(s)
  print('groups',n,'family count',np.sum(a>=a[-1]-1e-7),'of',len(a))
 # Median sky changes nonlinearly with sum. Build local sky-subtracted linear weights to stress-test all four.
 y,x=np.mgrid[-36:37,-36:37];d=x*x+y*y;r=d<=400;a=(d>26**2)&(d<=36**2)
 kernel=(r.astype(float)-a*(r.sum()/a.sum()))/5.5564
 v=np.stack([maps(img,kernel).mean(0)for img in f]);q=fullmax(v)
 vals=fluxpos(v.mean(0),p)
 print('linear-ap mJy',np.round(vals,4),'max count',(q[:,None]>=vals-1e-7).sum(0))
 print('chronological aperture early/late linear mJy',np.round([fluxpos(a.mean(0),p)for a in np.array_split(v,2)],4))
 print('aperture null thresholds',np.round(np.quantile(q,[.5,.95,.99]),4))
 print('linear aperture sensitivity to beam center offsets')
 for dx,dy in [(3,0),(-3,0),(0,3),(0,-3)]:
  pp=[dict(x=z['x']+dx,y=z['y']+dy)for z in p]
  print(dx,dy,np.round(fluxpos(v.mean(0),pp),3))
if __name__=='__main__':assess()
