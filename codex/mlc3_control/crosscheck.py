from forecast import *
def test():
 z=np.load('cutout.npz')
 y=z['y'].astype(float);tt=(z['t']-8647)[:,None]+dt*(np.arange(16)-7.5)[None,:]
 x,_=load()
 for tag,indices in [('early',np.arange(6)),('target',np.arange(6,9))]:
  coeff=np.linalg.lstsq(np.stack([T[indices]-8647,T[indices]*0+1]).T,x[indices],rcond=None)[0]
  ch=202660977-first-np.rint(coeff[0]*tt+coeff[1]).astype(int)
  d=np.r_[0,np.arange(32,1025,4),-np.arange(32,1025,4)]
  for subset,group in [(range(0,6,2),'ON'),(range(1,6,2),'OFF')]:
   v=np.zeros(len(d))
   for scan in subset:
    for j in range(16):
     r=y[scan,j];mad=np.median(abs(r-np.median(r)))
     sums=np.convolve(r,np.ones(3),'same')[ch[scan,j]+d]
     v+=sums/mad
   result=(v[0]-np.median(v[1:]))/np.median(abs(v[1:]-np.median(v[1:])))/1.4826022185
   truth=json.load(open('scores.json'))[tag][group+'_3_0'][0]
   assert abs(result-truth)<1e-4,(result,truth)
   print(tag,group,result,truth)
 print('MLc8 prior extraction')
 known=Path('mlc8_bins.txt').read_text().splitlines()
 assert np.array_equal(Y,-np.array([int(v.split()[3]) for v in known]))
 assert np.array_equal(np.array([int(v.split()[2]) for v in known]),[27,28,29,30,31,32,33,35,37])
 paths=models()
 for name,path in paths.items():
  idx=np.array(path['idx'])
  assert idx.shape==(6,16)
  print(name,'mean channel',idx.mean(axis=1))
if __name__=='__main__':test()
