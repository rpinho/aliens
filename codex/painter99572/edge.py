"""Check a larger image geometry range because the registered width hit the lower boundary."""
from pixels import *
y=clean(np.load('window.npz')['y'][:,:,22528:26624].astype(float))
z=clean(np.load('panels.npz')['samples'].astype(float))
def score(w):
 return float(rc(z[0],render(y[0],w,1,-1,0)))
w=max(range(1450,1610),key=score)
mat=rc(z[:,None],render(y,w,1,-1,0)[None])
print('expanded range',w,mat.diagonal(),mat.argmax(1))
assert (mat.argmax(1)==np.arange(6)).all()
Path('edge.json').write_text(json.dumps(dict(width=w,matrix=mat.round(6).tolist()),indent=2)+'\n')
