from pixels import *
def analyse():
 h=json.loads(Path('headers.json').read_text())[0]
 k=8000+int(round(h['channel']/512)*512)-h['channel']
 assert k==7999
 y=clean(np.load('all.npz')['data'][:,:,k-2048:k+2048].astype(float))
 z=clean(np.load('panels.npz')['samples'].astype(float))
 mat=rc(z[:,None],render(y,1524,1,-1,0)[None])
 print('fixed comparison',mat.round(4))
 passed=bool(np.all(np.diag(mat)>.4)and np.all(mat.argmax(1)==np.arange(6)))
 Path('image.json').write_text(json.dumps(dict(matrix=mat.round(6).tolist(),passed=passed),indent=2)+'\n')
if __name__=='__main__': control(); analyse()
