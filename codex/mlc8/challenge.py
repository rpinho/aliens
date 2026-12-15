"""Independent midpoint fit and track checks for Green Bank MLc8. No network."""
from analyze import *
def separate(z,t,ref,d):
 # Work directly in absolute channel number. Enumerate independent trajectories
 # at the 61 slope values and retest the winning bin with a time-domain fit.
 mid=np.arange(-15,16,2)*17.986224128/2
 spacing=2.835503418452676
 anchors=70992297+np.arange(-512,512)
 lt=[]
 for j in (0,2,4):
  best=-1e200
  for n in range(-30,31):
   p=np.rint(anchors[:,None]-mid*n/(spacing*100)).astype(int)-ref
   vals=np.sum(z[j][np.arange(16),p],axis=1)/4
   b=np.argmax(vals)
   if vals[b]>best:
    best=vals[b];line=(anchors[b],n,best)
  lt.append(line)
 peaks=np.array([l[0] for l in lt])
 times=t[::2].astype(float);a,b=np.polyfit(times,peaks-70992297,1)
 predicted=np.rint(a*(t[1::2,None]+mid)+b).astype(int)+70992297-ref
 # Sum by sliding a three-channel window across each observation.
 away=z[1::2]
 window=np.lib.stride_tricks.sliding_window_view(away,3,axis=-1).sum(-1)
 picks=window[np.arange(3)[:,None,None],np.arange(16)[None,:,None],predicted[:,:,None]+d-1]
 # Primary calculation and alternate prediction must agree for all columns.
 v,cb,cr=search(z[::2]);cent=cb[:,0]*df
 slope,_,_=fit(t[::2],cent,cr[:,0])
 g=cent.mean()+slope*(t[1::2,None]+x-times.mean())
 assert np.array_equal(peaks,70992297+cb[:,0])
 assert abs(-a*spacing-slope)<1e-12
 assert np.array_equal(predicted,np.rint(g/df).astype(int)+(70992297-ref))
 assert np.allclose(ap(away,g,d=d),picks.sum(axis=1),rtol=1e-12,atol=1e-10)
 return predicted,picks
def summary(m):
 s,k,n,p,sub=stats(m)
 return dict(score=s,ge=k,n=n,gate=p,scans=sub.tolist())
def compare(z,t,d):
 ref=70992297-z.shape[-1]//2
 pred,picks=separate(z,t,ref,d)
 away=z[1::2]
 mid=picks.sum(axis=1)
 pooled=summary(mid)
 leave_scan=[summary(np.delete(mid,i,axis=0))for i in range(3)]
 leave_row=[summary(mid-np.eye(3)[j,:,None]*picks[j,h])['score']for j in range(3)for h in range(16)]
 rng=np.random.default_rng(4202)
 score=picks[:,:,0].sum()
 ix=np.arange(16)[None,None,:]
 perm=rng.random((4096,3,16)).argsort(axis=2)
 shuffled=sum(away[np.arange(3)[None,:,None],ix,pred[np.arange(3)[None,:,None],perm]+k]for k in [-1,0,1]).sum(axis=(1,2))
 alloff=np.r_[0,np.arange(-d.max(),0),np.arange(1,d.max()+1)]
 def gather(data,off):
  return sum(data[np.arange(3)[:,None,None],np.arange(16)[None,:,None],pred[:,:,None]+off+k]for k in (-1,0,1))
 allap=gather(away,alloff)
 nearby=(abs(alloff)<=30)
 clip=summary(gather(np.clip(away,-3,3),d).sum(1))
 norm=summary(standard(picks).sum(1))
 out=dict(primary=pooled,scan_deleted=leave_scan,row_deleted_minmax=[min(leave_row),max(leave_row)],
 shuffled_ge=int((shuffled>=score).sum()),shuffled_n=len(shuffled),all_offsets=summary(allap.sum(1)),near_ge=int((allap[:,:,nearby].sum((0,1))[1:]>=score).sum()),
 clipped=clip,renormalized=norm)
 assert np.array_equal(allap[:,:,0],picks[:,:,0])
 return out,allap,alloff,picks
def onpaper():
 k=70992297-70989568
 src=np.load('snippet.npz',allow_pickle=False)
 z=standard(src['y'].astype(float))[:,:,k-1344:k+1344]
 t=src['t']-8647
 out,*_=compare(z,t,shifts[np.abs(shifts)<=1024])
 a=read('interim')['3']
 assert abs(a[0]-out['primary']['score'])<1e-9 and a[1]==out['primary']['ge']
 Path('interim_challenge.json').write_text(json.dumps(out,indent=2)+'\n')
 print(out)
if __name__=='__main__':onpaper()
