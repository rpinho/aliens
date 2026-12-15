from verify import *
def check():
 p=norm('frozen.json')['peaks']
 f=np.load('f.cache.npy')
 m=np.load('m.cache.npy');q=np.load('q.cache.npy')
 # Catch sign or normalization mistakes by injecting the calibrated mean PSF at exact offsets
 x,y=410,305
 im=np.zeros_like(f[0])
 for (dx,dy),s in zip(offset,sign):im[y+dy-40:y+dy+41,x+dx-40:x+dx+41]=s*t.mean(0)
 v=maps(im)
 np.testing.assert_allclose(v[:,y-y0,x-x0],1,atol=1e-8)
 assert np.unravel_index(v.mean(0).argmax(),v.shape[1:])==(y-y0,x-x0)
 # A constant additive row or column field cancels algebraically in the four-beam average
 gy,gx=np.indices(im.shape);r=np.sin(.2*gx)+np.cos(.07*gy)
 np.testing.assert_allclose(maps(im+r).mean(0),v.mean(0),atol=1e-8)
 # Orthogonal signs annihilate aligned source. Perturbed throw changes response.
 np.testing.assert_allclose(v[:,y-y0,x-x0]@[1,1,-1,-1],0,atol=1e-8)
 assert abs(v[:,y-y0+6,x-x0].mean())<.7
 # With a fixed bright source in every block, balanced signs attenuate it. Family tests must use maximum, not candidate-only sign counts.
 assert len(np.unique(signs(14),axis=0))==16384 and len(signs(7))==128
 np.testing.assert_allclose(q[-1],m.mean(0).max(),atol=1e-8)
 np.testing.assert_allclose(q[0],(-m.mean(0)).max(),atol=1e-8)
 assert np.sum(q>=q[-1]-1e-7)==1 and len(p)==4
 assert peaks(m[::2].mean(0))[0]['value']==p[0]['value']
 z=fluxpos(m[1::2],p);u=signs(7)@z
 np.testing.assert_array_equal((u.max(1)[:,None]>=u[-1]-1e-7).sum(0),[1,107,119,68])
 c=np.genfromtxt('completeness.csv',names=True,delimiter=',')
 assert len(c)==72 and (c['n']==2048).all()
 assert max(c[c['input_mjy']==0]['masked'])<.001
 assert min(c[c['input_mjy']==10]['full'])>.99 and min(c[c['input_mjy']==3.5]['masked'])>.95
 # Aperture has nonlinear median background. Estimate on final coadd, avoid assuming equality with mean of events.
 print('Passed offset, normalization, orthogonal-sign, row/column, exhaustive maximum, held-out family and injection controls.')
if __name__=='__main__':check()
