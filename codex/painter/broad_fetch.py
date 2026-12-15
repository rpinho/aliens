from retrieve import ByteRanges,archive,h5py,np,Path,json,ProcessPoolExecutor
from measure import search,predicted,center,raw
def extract(i):
 found={j:search(j) for j in (38,40,42)}
 c=center(i,predicted(i,found))
 h=ByteRanges(archive[str(i)])
 with h5py.File(h,'r') as f:
  d=f['data']
  j=353721345; margin=262144+1000
  arr=d[:,0,j-margin:j+margin]
  assert np.array_equal(arr[:,margin-3500:margin+3500],raw[str(i)])
 side=np.r_[np.arange(-56,-7),np.arange(8,57)]
 off=np.arange(-2048,2049)*128
 idx=c[:,None]+margin-3500+off[None,:]
 samples=arr[np.arange(16)[:,None,None],idx[:,:,None]+side]
 md=np.median(samples,axis=2)
 mad=np.median(abs(samples-md[:,:,None]),axis=2)
 sig=arr[np.arange(16)[:,None,None],idx[:,:,None]+np.arange(-1,2)]
 np.savez_compressed('../raw/controls'+str(i)+'.npz',sig=sig,md=md,mad=mad,audit=samples[:,::64],offset=off,center=c)
 Path('../raw/check'+str(i)+'.txt').write_text(json.dumps(h.log))
 print(i,'bytes',sum(r[1] for r in h.log),flush=True)
if __name__=='__main__':
 with ProcessPoolExecutor(3) as p:list(p.map(extract,[39,41,43]))
