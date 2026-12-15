"""Optional auxiliary control using the original pipeline's unrelated visits of these fibers."""
from pathlib import Path
import csv,sys,numpy as np,pandas as pd
from fit import writer,rows
out=[]
for path in sorted((Path(sys.argv[1])/'results/exp').glob('*/forced.npz')):
 fm=pd.read_parquet(path.parent/'fibermap.parquet',columns=['TARGETID','FIBER','FIBERSTATUS','OBJTYPE','FIDX','SPECTYPE','Z'])
 with np.load(path) as f:
  for r in {r['target']:r for r in rows}.values():
   q=fm[(fm.FIBER==int(r['fiber']))&(fm.TARGETID!=int(r['target']))&(fm.FIBERSTATUS==0)&(fm.OBJTYPE=='TGT')]
   if len(q)!=1:continue
   j=int(q.FIDX.iloc[0]);b=r['cam'];c=b+r['petal']
   if 'F_'+c not in f.files:continue
   w=np.load(path.parent/f'wave_{b}.npy');l=float(r['line']);i=np.argmin(abs(w-l))
   a=f['F_'+c][j].astype(float);s=f['S_'+c][j].astype(float)
   if not s[i]>0:continue
   ok=(abs(w-l)>20)&(abs(w-l)<80)&(s>0)
   score=a[i]/s[i]
   out.append(dict(line=l,exp=int(path.parent.name),target=int(q.TARGETID.iloc[0]),spectype=q.SPECTYPE.iloc[0],redshift=q.Z.iloc[0],fiber=r['fiber'],score=score,n_local=sum(ok),n_local_gt4=sum(a[ok]/s[ok]>4)))
writer('same_fiber.csv',out)
