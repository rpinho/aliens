from measure import *
def load_norm(i):
 d=np.load('controls'+str(i)+'.npz')
 md=d['md'];mad=d['mad'];sig=d['sig'];au=d['audit']
 assert np.array_equal(d['offset'],np.arange(-2048,2049)*128)
 assert np.array_equal(np.median(au,axis=2),md[:,::64])
 assert np.array_equal(np.median(abs(au-md[:,::64,None]),axis=2),mad[:,::64])
 reg=raw[str(i)]
 c=center(i,predicted(i,{j:search(j) for j in [38,40,42]}))
 assert np.array_equal(c,d['center'])
 side=np.r_[np.arange(-56,-7),np.arange(8,57)]
 assert np.array_equal(au[:,32,:],reg[np.arange(16)[:,None],c[:,None]+side])
 assert np.array_equal(sig[:,2048,:],reg[np.arange(16)[:,None],c[:,None]+[-1,0,1]])
 assert np.all(mad>0)
 return (sig.astype(float)-md[:,:,None])/(1.4826*mad[:,:,None])
def run_broad():
 w={i:load_norm(i) for i in [39,41,43]}
 rows=[]
 for clip in [None,3.]:
  for ids in [(39,),(41,),(43,),(39,41,43),(41,43),(39,43),(39,41)]:
   for phase,idx in [('all',slice(None)),('early',slice(0,8)),('late',slice(8,None))]:
    sig=np.concatenate([w[i][idx] for i in ids])
    if clip:sig=np.clip(sig,-clip,clip)
    val=sig.sum(axis=(0,2))/np.sqrt(3*len(sig))
    sc=val[2048]
    controls=np.delete(val,2048)
    ge=(controls>=sc).sum()
    rows.append(dict(scans='+'.join(map(str,ids)),phase=phase,clip=clip or 'none',score=sc,n_ge=ge,n=len(controls),rank=(ge+1)/len(val),max_control=max(controls)))
 dump('broad',rows)
 return rows
if __name__=='__main__':run_broad()
