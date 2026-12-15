from common import *
import tempfile,h5py,hdf5plugin,json
root=Path(sys.argv[1]).resolve()
refs={}
for name in ['radioarc','mlc8','radionext']:
 base=sibling(name)
 info=json.loads((base/'times.json').read_text())['data']
 if name=='radioarc':info+=json.loads((base/'original_query.json').read_text())['data']
 for m in json.loads((base/'headers.json').read_text()):
  rec=next(a for a in info if a['id']==m['id'])
  refs[m['header']['tstart']]=(root/name/'cache',rec,m)
assert len(refs)==32
_,ctr,rate,_=rawcenter()
bands=[];mirrors=[];rows=[];peaks=[];ch=[];total=0
shifts=np.arange(low+1024-mid,high-1024-mid)
for i,key in enumerate(sorted(refs)):
 cache,rec,m=refs[key]
 with tempfile.NamedTemporaryFile(dir='.') as buf:
  buf.truncate(rec['size'])
  assert len(m['reads'])==35
  for p,n,dig in m['reads']:
   b=(cache/(Path(rec['url']).name+f'.{p}.{n}')).read_bytes()
   assert len(b)==n and hashlib.sha256(b).hexdigest()==dig
   buf.seek(p);buf.write(b);total+=n
  buf.flush()
  with h5py.File(buf.name)as h:
   z=h['data']
   assert z.chunks==(1,1,1048576)
   q=70992297-mid
   a=z[:,0,q:q+1048576]
 assert hashlib.sha256(a[:,mid-8192:mid+8192].tobytes()).hexdigest()==m['sha']
 assert a[:,dc-32:dc+33].sum(0).argmax()==32
 bands.append(a[:,647000:653000].copy());mirrors.append(a[:,303703-2048:303703+2048].copy())
 track=np.rint(ctr[i]+rate[i]*x/DF).astype(int)
 full=np.zeros(len(shifts),float)
 flags=[]
 for j,v in enumerate(a):
  s=zscore(v[low:high]);idx=track[j]+shifts-low
  assert idx.min()>=1 and idx.max()<len(s)-1
  full+=(s[idx-1]+s[idx]+s[idx+1])/np.sqrt(48)
  flags.append((np.pad(s,(0,1024),constant_values=-np.inf).reshape(-1,2048).max(1)>8))
 rows.append(full.astype('f4'));peaks.append(np.array(flags).sum(0))
 print(i+26,hashlib.sha256(a.tobytes()).hexdigest(),flush=True)
print('raw ranges',32*35,'bytes',total)
assert np.array_equal(np.array(bands)[old],np.load(sibling('radiostability')/'band.npz')['y'])
assert np.array_equal(np.array(mirrors)[old],np.load(sibling('radiostability')/'mirror.npz')['y'])
np.savez_compressed('extra.npz',bands=np.array(bands)[new],mirror=np.array(mirrors)[new])
np.savez('full.npz',tracks=rows,coarse=peaks)
