from register import *
import sys
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path('../radio_recovery')
data=np.load(base/'windows.npz')
spans=list(csv.DictReader(open(base/'spans.csv')))
raw=np.stack([data['G21-06_'+r['scan']]for r in spans if r['case']=='G21-06'])
x=np.arange(1,775)
y=ranks(np.load('panels.npz')['6'][:,:,x])
candidates=[]
for n in range(1026,1035):
 for delta in range(-2,3):
  j=2048+delta+np.floor(x*n/774).astype(int)-n//2
  b=ranks(raw[:,:,j])
  cells=metric(y[:,:8],b[:,:8]);test=metric(y[:,8:],b[:,8:])
  candidates.append((n,delta,cells,test))
with open('width.csv','w')as f:
 w=csv.writer(f);w.writerow('block width delta first8 last8'.split())
 for k in range(6):
  n,d,c,t=max(candidates,key=lambda item:item[2][k])
  w.writerow([k+1,n,d,round(float(c[k]),6),round(float(t[k]),6)])
