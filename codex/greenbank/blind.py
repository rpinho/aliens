"""Additional crosscheck. Repeat the same block-wide linear scan in adjacent 1024-channel windows."""
from diagnostics import *
def run():
 x=np.load('powers.npz')['power']
 out=[]
 for i in range(12):
  z=normalize(x[i]);rates=np.arange(-30,31)*.01
  scores=np.stack([track(z,0.,r,span=1) for r in rates])
  # Nearest reference channel index differs by one channel from conventional block center
  delta=(d[i]['channel']//1024)*1024-d[i]['channel']
  pid=6400+delta+np.arange(1024)
  blocks=np.arange(-5,6);mx=[scores[:,pid+1024*k].max() for k in blocks]
  p,b=np.unravel_index(np.argmax(scores[:,pid]),(len(rates),len(pid)))
  f=mid+(delta+b)*df
  out.append(dict(scan=i,case=arc[i]['candidate'],offset=f,rate=rates[p],score=mx[5],delta_expected=f-prediction(i)[0],adjacent_max=max(mx[:5]+mx[6:]),n_ge=sum(x>=mx[5] for x in mx)-1))
 dump('unanchored',out)
if __name__=='__main__':run()
