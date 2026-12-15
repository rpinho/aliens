from register import *
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../radio_recovery')
data=np.load(base/'windows.npz')
spans=list(csv.DictReader(open(base/'spans.csv')))
panels=np.load('panels.npz')
with open('residual.csv','w')as f:
 w=csv.writer(f);w.writerow('case block delta fit held otherHeld'.split())
 for row in csv.DictReader(open('matches.csv')):
  cid=row['case'];n=int(row['width']);off=int(row['off']);direction=int(row['sign'])
  if n<770:
   x=np.rint((np.arange(n)+.5)*774/n).astype(int)
   j=np.arange(n)
  else:
   x=np.arange(1,775)
   j=np.floor(x*n/774).astype(int)
  raw=np.stack([data[cid+'_'+r['scan']]for r in spans if r['case']==cid and not r['target'].endswith('C07')])
  a=panels[str(int(cid[-1]))]
  y=ranks(a[:,:,x])
  shift=np.arange(-4,5)
  j=2048+off+direction*(j-n//2)+shift[:,None]
  b=ranks(raw[:,:,j].transpose(0,2,1,3))
  fit=metric(y[:,None,::2,:],b[:,:,::2,:])
  held=metric(y[:,None,1::2,:],b[:,:,1::2,:])
  for k,i in enumerate(fit.argmax(1)):
   w.writerow([cid,k+1,shift[i],round(float(fit[k,i]),6),round(float(held[k,i]),6),round(float(np.delete(held[k],i).max()),6)])
