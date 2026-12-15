import numpy as np,json
from pathlib import Path
def collect():
 d={};logs={}
 for n,indices in [(4,[2,19,31,42,48]),(16,[*range(31,37),*range(48,54)])]:
  for i in indices:
   k=f'p{i}_{n}'
   p=np.load('../raw/'+k+'.npz')
   d[k]=p['power'];logs[k]=json.loads(str(p['log']))
 np.savez_compressed('slices.npz',**d)
 Path('reads.json').write_text(json.dumps(logs,indent=1)+'\n')
if __name__=='__main__':collect()
