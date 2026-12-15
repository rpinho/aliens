from header import File,records,h5py,np,json,Path,hashlib
import concurrent.futures,sys
R=records()
groups=[2,19,31,42,48]
def save(i,rows):
 path=Path('../raw')/f'p{i}_{len(rows)}.npz'
 if path.exists():return
 f=File(R[i]);f.block(0,65536)
 with h5py.File(f,'r')as h:
  d=h['data']
  df=d.attrs['foff']*1e6
  j=round((3427507728.-d.attrs['fch1']*1e6)/df)
  x=np.stack([d[n,0,j-4096:j+4097]for n in rows])
 assert x.shape==(len(rows),8193) and np.isfinite(x).all()
 np.savez_compressed(path,power=x,log=json.dumps(f.log))
 print(i,len(rows),sum(s[1] for s in f.log),flush=True)
if __name__=='__main__':
 Path('../raw').mkdir(exist_ok=True)
 with concurrent.futures.ProcessPoolExecutor(6)as p:
  if len(sys.argv)==1:args=[(i,[0,5,10,15])for i in groups]
  else:args=[(int(i),list(range(16)))for i in sys.argv[1:]]
  futures=[p.submit(save,*arg) for arg in args]
  for f in concurrent.futures.as_completed(futures):
   if f.exception():print('ERR',repr(f.exception()),flush=True)
