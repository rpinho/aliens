from pixels import *
def run():
 a=json.loads(Path('headers.json').read_text())[0]
 data=np.load('all.npz')['data']
 im=clean(np.load('panels.npz')['samples'].astype(float))
 ret={}
 for label,fr in [('text',1412483930),('image',1412485390)]:
  chan=round((fr-a['fch1_hz'])/a['df']/512)*512
  k=8000+chan-a['channel']
  y=clean(data[:,:,k-2048:k+2048].astype(float))
  mat=rc(im[:,None],render(y,1524,1,-1,0)[None])
  passed=bool(np.all(np.diag(mat)>.4)and np.all(mat.argmax(1)==np.arange(6)))
  ret[label]=dict(label_hz=fr,channel=chan,grid_hz=a['fch1_hz']+chan*a['df'],matrix=mat.round(6).tolist(),passed=passed)
  print(label,chan,passed,np.diag(mat))
 assert ret['text']['matrix']==json.loads(Path('image.json').read_text())['matrix']
 assert ret['text']['channel']-ret['image']['channel']==512
 Path('secondary.json').write_text(json.dumps(ret,indent=2)+'\n')
if __name__=='__main__':run()
