from retrieve import archive,ByteRanges,h5py
import numpy as np,json,csv
def get(i):
 h=ByteRanges(archive[i])
 with h5py.File(h,'r') as f:
  a=f['data'].attrs
  r=dict(scan=i,name=str(a['source_name']),src_raj=float(a['src_raj']),src_dej=float(a['src_dej']),ts=float(a['tstart']),freq=float(a['fch1']),df=float(a['foff']),bytes=sum(q[1] for q in h.log))
  print(r,flush=True)
  return r
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 with ProcessPoolExecutor(4) as p:rows=list(p.map(get,range(12)))
 with open('pointings.csv','w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n');w.writeheader();w.writerows(rows)
